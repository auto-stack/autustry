"""One end-to-end component merge check. Requires an explicitly prepared AV worker."""
from probe import AV, META, ROOT, START, change, require, send
from methods import project_hash
from bodies import BODIES, CAPS
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter

JOIN = "a_join.at"
LEFT = "z_left.at"
RIGHT = "z_right.at"
LAYOUT = "z_layout.at"
A = '"A", "0", "normal", ""'
Z = '"Z", "0", "normal", ""'
BOTH = A + ", " + Z
STEPS = '"apply", "step"'
CALL = """    p.apply(2)
    return p.p_2_amount * 100 + p.p_0_audit"""
# Aliases A and Z refer to Beta and Alpha, respectively. Source rows
# are deliberately in the opposite order to the original component names.
EXTRA = """use nodes.Middle
use nodes.Leaf
use nodes.Base
"""
NODES = "pub type Middle {}\npub type Leaf {}\npub type Base {}\n"
GRAPH = ', "Middle", "0", "support", "Base", "Leaf", "0", "support", "Base", "Base", "0", "support", ""'
RULE_ERRORS = {
    "no-import": (A, '"Other", "0", "normal", ""', "cte.component"),
    "duplicate": (A, Z, "cte.duplicate"),
    "nan": (A, '"A", "NaN", "normal", ""', "cte.component"),
    "overflow": (A, '"A", "1e100", "normal", ""', "cte.component"),
    "bad-mode": (A, '"A", "0", "always", ""', "cte.component"),
    "bad-dep": (A, '"A", "0", "normal", "Gone"', "cte.component"),
    "cycle": (BOTH, '"A", "1", "normal", "Z", "Z", "0", "normal", "A"', "cte.cycle"),
    "self-cycle": (A, '"A", "0", "normal", "A"', "cte.cycle"),
    "only-support": (BOTH, '"A", "0", "support", ""', "cte.component"),
    "two-replacements": (BOTH, BOTH.replace("normal", "replace"), "cte.ambiguous"),
    "missing-method": (STEPS, '"apply", "unknown"', "cte.method"),
    "name": (STEPS, '"{type}", "step"', "cte.name"),
    "field-clash": (STEPS, '"p_2_amount", "step"', "cte.duplicate"),
    "arity": (BOTH, '"A", "1", "normal"', "attribute-argument"),
    "non-string": (A, '"A", 1, "normal", ""', "attribute-argument"),
    "too-many": (BOTH, ", ".join([A] * 9), "cte.budget"),
    "edge-budget": (A, '"A", "0", "normal", "' + ("Z " * 9) + '"', "cte.budget"),
}
BODY_ERRORS = {
    "readonly-layout": (LAYOUT, "    amount int", "    #[readonly]\n    amount int"),
    "wrong-layout": (LAYOUT, "    amount int", "    amount bool"),
    "no-layout": (LAYOUT, "    amount int", "    amount2 int"),
    "arity-mismatch": (RIGHT, "step(factor int)", "step()"),
    "local-leak": (RIGHT, "var value = self.amount", "var value = previous"),
    "mutating-let": (RIGHT, "var value", "let value"),
    "free-call": (LEFT, "self.amount + delta\n        self.audit", "self.score(delta)\n        self.audit"),
    "loop": (RIGHT, "value = value * 2", "loop { break }"),
    "branch-leak": (RIGHT, "var value = self.amount", "if factor > 0 { var value = self.amount }"),
    "bad-return": (LEFT, "{ return }", "{ return 12 }"),
    "over-depth": (RIGHT, "value * 2", "value" + " + 1" * 32),
}
# Both the original component and the generated function are checked. These
# controls isolate the same tail normalization without any projection.
PLAIN = """type Reading {
    n int
    mut fn change(x int) void {
        if x == 2 { self.n = 6
            return
        } else { self.n = 7
            return
        }
    }
}
fn main() int {
    var obj = Reading { n: 4 }
    obj.change(2)
    return obj.n
}
"""
PLAIN_OTHER = change(PLAIN, "obj.change(2)", "obj.change(1)")
FREE = """fn choose(x int) void { if x == 2 { if x > 1 { return } else { return } } else { return } }
fn main() int { choose(2)
return 42 }"""
CONTROL = {
    "plain-method": (PLAIN, 6),
    "plain-else": (PLAIN_OTHER, 7),
    "fallthrough": (change(PLAIN_OTHER, "self.n = 7\n            return", "self.n = 7"), 7),
    "plain-nested": (FREE, 42),
    "plain-loop": ("fn choose() void { loop { return } }\nfn main() int { choose()\nreturn 42 }", 42),
    "plain-loop-break": ("fn choose(x int) int { loop { if x > 0 { break } else { return 4 } }\n"
                         "return 8 }\nfn main() int { return choose(1) + choose(0) }", 12),
    "plain-loop-nested": ("fn choose() void { loop { loop { return } } }\n"
                          "fn main() int { choose()\nreturn 42 }", 42),
    "break-bypasses-return": ("fn choose(x int) void { loop { if x > 0 { break }\nreturn } }\n"
                              "fn main() int { choose(1)\nreturn 42 }", 42),
    "break-before-arms": ("fn choose(x int) void { loop { if x > 0 { break }\n"
                          "if x < 0 { return } else { return } } }\n"
                          "fn main() int { choose(0)\nchoose(1)\nreturn 42 }", 42),
    "break-inner": ("fn choose() void { loop { loop { break }\nreturn } }\n"
                    "fn main() int { choose()\nreturn 42 }", 42),
    "continue-only": ("fn choose(x int) void { loop { if x > 0 { continue }\nreturn } }\n"
                      "fn main() int { choose(0)\nreturn 42 }", 42),
    "script-return": ("if true { return } else { return }", None),
    "script-fallthrough": ("if true { return }", None),
    "explicit-dead": (change(PLAIN, "        }\n    }", "        }\n        self.n = 12\n    }"), "dead"),
}


def control(case, worker, root):
    source, expected = CONTROL[case]
    row = send(worker, root / "store", source, (AV,))
    if expected == "dead":
        require(row["outcome"] == "diag" and row["value"] is None
                and row["counters"]["runtime_calls"] == 0, row)
        d = row["diag"]
        require((d["stage"], d["code"], d["path"]) ==
                ("verify", "verify.block-structure", "main.at"), row)
        lo, hi = d["span"]["start"], d["span"]["end"]
        require(source[lo:hi] == "self.n = 12", row)
    else:
        require(row["outcome"] == "success" and row["diag"] is None
                and row["value"] == expected, row)
        require(row["channel"] == ("unit" if expected is None else "value"), row)
        calls = 2 if case in {"plain-loop-break", "break-before-arms"} else 1
        require(row["counters"]["runtime_calls"] == (0 if expected is None else calls), row)


CASES = (
    *CONTROL,
    "sample", "order", "priority", "negative-zero", "early", "early-last",
    "both-branches", "inner", "rebind", "component-local", "no-argument",
    "changed", "replace", "higher", "tie", "value", "value-else", "specific",
    "diamond", "duplicate-path", "support-cycle", "replace-over-deps", "lower-tie",
    "loser-signature", "two-aliases", "same-name", "getter", "conflict", "orphan",
    "standalone", "private", "denied", "fields-denied", "recovery", "no-implicit",
    "component-round", "eight", "fits", "over-budget", "full-depth",
    *RULE_ERRORS, *BODY_ERRORS,
)


def exercise(case, worker, root):
    if case in CONTROL:
        return control(case, worker, root)
    directory = ROOT / "components"
    files = {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.glob("*.at"))}
    main = files.pop("main.at")
    rule, left, right = files[JOIN], files[LEFT], files[RIGHT]
    view = change(main, CALL, "    return p.apply(2)")
    score = change(rule, STEPS, '"apply", "score"')

    def check(expected, *, entry=main, modules=None, join=None, caps=CAPS,
              path=JOIN, token="ct_merge", calls=1):
        bundle = None if modules is False else {**files, **(modules or {})}
        if join is not None:
            bundle[JOIN] = join
        row = send(worker, root / "store", entry, caps, files=bundle)
        counts = row["counters"]
        require(counts["ct_execute"] == counts["ct_hits"] == 0, row)
        if bundle is not None:
            require(row["source_hash"] == project_hash(entry, bundle), row)
        if type(expected) is int:
            require(row["outcome"] == "success" and row["channel"] == "value"
                    and row["diag"] is None and type(row["value"]) is int
                    and row["value"] == expected and counts["runtime_calls"] == calls, row)
            return row["source_hash"]
        require(row["outcome"] == "diag" and row["value"] is None
                and counts["runtime_calls"] == 0, row)
        d = row["diag"]
        require((d["stage"], d["code"], d["path"]) == ("bind", "source." + expected, path), row)
        data = (entry if path == "main.at" else bundle[path]).encode()
        lo, hi = d["span"]["start"], d["span"]["end"]
        require(0 <= lo < hi <= len(data) and token.encode() in data[lo:hi], row)

    def graph(rows, result, suffix=GRAPH):
        join = change(EXTRA + score, BOTH, rows + suffix)
        check(result, entry=view, join=join, modules={"nodes.at": NODES})

    if case in RULE_ERRORS:
        old, new, code = RULE_ERRORS[case]
        check(code, join=change(rule, old, new))
    elif case in BODY_ERRORS:
        path, old, new = BODY_ERRORS[case]
        if case == "local-leak":
            files[LEFT] = change(left, "let value = self.amount + delta\n        self.audit",
                                 "let previous = 8\n        let value = self.amount + delta\n        self.audit")
        code = "cte.budget" if case == "over-depth" else "cte.method"
        check(code, modules={path: change(files[path], old, new)})
    elif case == "sample":
        check(1812)
    elif case == "order":
        original = check(1812)
        files = dict(reversed(list(files.items())))
        require(check(1812) == original, "file order altered project identity")
        check(1812, join=change(rule, BOTH, Z + ", " + A))
    elif case in ("priority", "negative-zero"):
        priority = "-0.5" if case == "priority" else "-0"
        check(1321, join=change(rule, '"A", "0"', f'"A", "{priority}"'))
    elif case == "early":
        check(812, entry=change(main, "apply(2)", "apply(0)"))
        # Keep the outer condition true but miss the nested early return.
        check(612, entry=change(main, "apply(2)", "apply(0)").replace("bias: 3", "bias: -1"))
    elif case == "early-last":
        update = change(right, "self.amount = value", "if factor > 0 { return }\n        self.amount = value")
        check(912, modules={RIGHT: update})
    elif case == "both-branches":
        tail = "if delta == 2 { return } else { self.amount = value\n return }"
        update = change(left, "self.amount = value + self.bias", tail)
        check(812, modules={LEFT: update})
        check(1012, entry=change(main, "apply(2)", "apply(1)"), modules={LEFT: update})
    elif case == "inner":
        block = """let flag = delta < 3
        if flag {
            let local = value + self.bias
            self.amount = local
        } else {
            let local = value - self.bias
            self.amount = local
        }"""
        update = change(left, "self.amount = value + self.bias", block)
        check(1812, modules={LEFT: update})
        check(1012, entry=change(main, "apply(2)", "apply(4)"), modules={LEFT: update})
    elif case == "rebind":
        # Both sources have a local called value. Each also needs its own original parameter.
        update = change(right, "value * 2", "value * factor + factor")
        check(2012, modules={RIGHT: update})
    elif case == "component-local":
        check(1812, modules={LEFT: left.replace("value", "__ace_merge_251"),
                             RIGHT: right.replace("value", "__ace_merge_251")})
    elif case == "no-argument":
        lhs = left.replace("step(delta int)", "step()").replace("delta", "2", 2)
        rhs = change(right, "step(factor int)", "step()")
        check(1812, modules={LEFT: lhs, RIGHT: rhs}, entry=change(main, "apply(2)", "apply()"))
    elif case == "changed":
        old = check(1812)
        updated = change(right, "value * 2", "value * 3")
        new = check(2712, modules={RIGHT: updated})
        require(old != new and check(1812) == old, (old, new))
    elif case == "replace":
        check(802, join=change(rule, A, A.replace("normal", "replace")))
    elif case == "higher":
        # Alpha wins at 1 even though Beta explicitly replaces at 0.
        rows = A.replace("normal", "replace") + ", " + Z.replace('"0"', '"1"')
        check(901, join=change(rule, BOTH, rows))
    elif case == "tie":
        check("cte.ambiguous", entry=view, join=score)
    elif case == "value":
        check(38, entry=view, join=change(score, A, A.replace('"0"', '"1.5"')))
    elif case == "value-else":
        winner = change(score, Z, Z.replace('"0"', '"1"'))
        check(3, entry=change(view, "apply(2)", "apply(0)"), join=winner)
        check(6, entry=view, join=winner)
    elif case == "specific":
        # Equal direct degree. Alpha has two distinct transitive dependencies.
        graph('"A", "0", "normal", "Base", "Z", "0", "normal", "Middle"', 6)
    elif case == "diamond":
        # Paths through Middle and Leaf converge on Base. Both closures contain three nodes.
        graph('"A", "0", "normal", "Middle Leaf", "Z", "0", "normal", "Middle Leaf Base"',
              "cte.ambiguous")
    elif case == "duplicate-path":
        graph('"A", "0", "normal", "Base Base", "Z", "0", "normal", "Base"', "cte.ambiguous")
    elif case == "support-cycle":
        graph(BOTH, "cte.cycle", change(GRAPH, '"Base", "0", "support", ""',
                                      '"Base", "0", "support", "Middle"'))
    elif case == "replace-over-deps":
        graph('"A", "0", "replace", "", "Z", "0", "normal", "Middle Leaf"', 38)
    elif case == "lower-tie":
        third = "pub type Third { fn score(k int) int { return k + 80 } }"
        header = "use third.Third\n" + score
        join = change(header, BOTH, BOTH + ', "Third", "1", "normal", ""')
        check(82, entry=view, join=join, modules={"third.at": third})
    elif case == "loser-signature":
        different = change(right, "step(factor int)", "step()")
        check("cte.method", join=change(rule, Z, Z.replace("normal", "replace")),
              modules={RIGHT: different})
    elif case == "two-aliases":
        duplicate = change(rule, "z_left.Alpha", "z_right.Beta")
        check("cte.duplicate", join=duplicate)
    elif case == "same-name":
        check("cte.ambiguous", modules={RIGHT: change(right, "Beta", "Alpha")},
              join=change(rule, "Beta", "Alpha"))
    elif case == "getter":
        join = change(rule, "#[ct_merge", '#[ct_getters("read_{field}")]\n#[ct_merge')
        entry = change(main, "p.p_2_amount *", "p.read_p_2_amount() *")
        check(1812, join=join, entry=entry, calls=2)
    elif case == "conflict":
        join = change(rule, "#[ct_merge", '#[ct_methods("old", "step")]\n#[ct_merge')
        check("cte.record", join=join)
    elif case == "orphan":
        join = change(rule, '#[ct_from("Counter", "Packet", "p_{index}_{field}")]', "")
        check("cte.record", join=join)
    elif case == "standalone":
        entry = '#[ct_merge("apply", "step", "A", "1", "normal", "")]\ntype Rule {}\nfn main() int { return 0 }'
        check("attribute-position", entry=entry, modules=False, path="main.at")
    elif case == "private":
        check("module-private", modules={LEFT: change(left, "pub type", "type")}, token="Alpha")
    elif case == "denied":
        check(1812)
        check("cte.method-capability", caps=(AV, META))
        check(1812)
    elif case == "fields-denied":
        check("cte.meta-capability", caps=(AV, BODIES), token="ct_from")
    elif case == "recovery":
        check(1812)
        check("cte.ambiguous", join=score, entry=view)
        check(1812)
    elif case == "no-implicit":
        text = change(rule, '#[ct_merge(' + STEPS + ', ' + BOTH + ')]', "")
        check("undefined", join=text, path="main.at", token="apply")
    elif case == "component-round":
        # A pending ct_from output, not a handwritten component method.
        source = """use z_layout.Counter
#[ct_from("Counter", "Projected", "{field}")]
#[ct_getters("get_{field}")]
pub type SourceRule {}
"""
        join = """use z_layout.Counter
use z_pending.Projected as Iter
#[ct_from("Counter", "Packet", "p_{index}_{field}")]
#[ct_merge("apply", "get_amount", "Iter", "0", "normal", "")]
pub type OutputRule {}
"""
        check(4, entry=change(view, "p.apply(2)", "p.apply()"), join=join, modules={"z_pending.at": source})
    elif case == "eight":
        types = [f"Row{i}" for i in range(6)]
        imports = "".join(f"use support.{name}\n" for name in types)
        group = "".join(f', "{name}", "0", "support", ""' for name in types)
        records = "".join(f"pub type {name} {{}}\n" for name in types)
        check(1812, join=imports + change(rule, BOTH, BOTH + group), modules={"support.at": records})
    elif case in ("fits", "over-budget"):
        # Each direct constant write is one statement plus one literal.
        # The synthetic scope adds a loop and a break, so 127 writes cost exactly 256.
        count = 127 if case == "fits" else 128
        writes = "\n".join(f"self.amount = {n}" for n in range(count))
        source = "pub type Alpha { amount int\n mut fn step(x int) void {\n" + writes + "\n} }"
        check(12600 if count == 127 else "cte.budget", modules={LEFT: source}, join=change(rule, BOTH, Z))
    elif case == "full-depth":
        check(4012, modules={RIGHT: change(right, "value * 2", "value" + " + 1" * 31)})
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-components-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
