"""Run one entity composition check against an explicitly prepared AV worker."""
from probe import AV, META, ROOT, START, change, require, send
from bodies import BODIES, CAPS
from methods import project_hash
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter

MAKE = "b_make.at"
NEXT = "a_next.at"
TOP = "z_top.at"
LEFT = "z_left.at"
RIGHT = "z_right.at"
STATE = "z_state.at"
POLICY = '"step", "1", "normal"'
ROOTS = '"Device", "Root"'
RULE = '#[ct_entity(' + ROOTS + ')]'
DETAIL = "    return d.score() * 10000 + s.read_p_amount() * 100 + s.read_p_audit()"
SIMPLE = "use b_make.Device\nfn main() int { return 1 }"
# The result packs score, final amount and the ordered audit digits.
# Alpha adds the argument and bias. Beta doubles the updated amount.
SAMPLE = 211812
ENTITY_ERRORS = {
    "root-not-imported": (MAKE, ROOTS, '"Device", "Bundle"', "cte.component"),
    "duplicate-root": (MAKE, ROOTS, ROOTS + ', "Root"', "cte.duplicate"),
    "unmarked-root": (TOP, '#[ct_component("normal", "amount bias")]\n', "", "cte.component"),
    "unmarked-link": (STATE, '#[ct_component("normal", "")]\n', "", "cte.component"),
    "missing-owner": (STATE, '"base"', '"normal"', "cte.ownership"),
    "two-owners": (RIGHT, '"audit amount"', '"audit"', "cte.duplicate"),
    "missing-local-field": (TOP, '"amount bias"', '"amount bias missing"', "cte.component"),
    "missing-method": (RIGHT, POLICY, '"other", "1", "normal"', "cte.component"),
    "readonly-owner": (STATE, "    amount int", "    #[readonly]\n    amount int", "cte.method"),
    "bad-signature": (RIGHT, "step(factor int)", "step()", "cte.method"),
    "out-of-scope": (RIGHT, "var value = self.amount", "var value = delta", "cte.method"),
    "method-field-clash": (STATE, "audit int", "audit int\n    step int", "cte.duplicate"),
    "path-to-self": (TOP, "right A", "right A\n    again Bundle", "cte.cycle"),
    "member-clash": (TOP, "fn score()", "fn get_amount() int { return 0 }\n    fn score()",
                     "cte.duplicate"),
}
ANNOTATION_ERRORS = {
    "invalid-role": (RIGHT, '"normal", "audit amount"', '"opt", "audit amount"', "cte.component"),
    "invalid-mode": (RIGHT, POLICY, '"step", "1", "support"', "cte.component"),
    "invalid-priority": (RIGHT, POLICY, '"step", "NaN", "normal"', "cte.component"),
    "duplicate-borrow": (RIGHT, '"audit amount"', '"audit amount audit"', "cte.duplicate"),
    "duplicate-policy": (RIGHT, POLICY, POLICY + ", " + POLICY, "cte.duplicate"),
    "component-arity": (RIGHT, POLICY, '"step", "1"', "attribute-argument"),
    "entity-arity": (MAKE, ROOTS, '"Device"', "attribute-argument"),
    "non-string": (MAKE, ROOTS, '"Device", 1', "attribute-argument"),
    "root-limit": (MAKE, ROOTS, ROOTS + ', "Root"' * 8, "cte.budget"),
    "bad-name": (MAKE, ROOTS, '"{field}Bad", "Root"', "cte.name"),
}
CASES = (
    "sample", "early", "priority", "equal-priority", "replace", "higher", "value-priority",
    "diamond-tie", "two-roots", "repeated-path", "root-subset", "two-entities", "aliases",
    "unrelated", "separate-base", "template", "changed", "expanded", "order", "borrow-type",
    "readonly", "bool", "project-method", "all-rounds", "eight", "nine", "method-limit",
    "alias-duplicate", "overlap", "fields-denied", "methods-denied", "recovery",
    *ENTITY_ERRORS, *ANNOTATION_ERRORS,
)


def exercise(case, worker, root):
    directory = ROOT / "entities"
    files = {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.glob("*.at"))}
    main = files.pop("main.at")
    make, top, left, right, state, snapshot = (files[p] for p in (MAKE, TOP, LEFT, RIGHT, STATE, NEXT))

    def check(expected, *, entry=main, modules=None, caps=CAPS, calls=6, path=MAKE, token="ct_entity"):
        bundle = {**files, **(modules or {})}
        result = send(worker, root / "store", entry, caps, files=bundle)
        counts = result["counters"]
        require(counts["ct_execute"] == counts["ct_hits"] == 0, result)
        require(result["source_hash"] == project_hash(entry, bundle), result)
        if type(expected) is int:
            require(result["outcome"] == "success" and result["diag"] is None
                    and result["channel"] == "value" and type(result["value"]) is int
                    and result["value"] == expected and counts["runtime_calls"] == calls, result)
            return result["source_hash"]
        require(result["outcome"] == "diag" and result["value"] is None
                and counts["runtime_calls"] == 0, result)
        d = result["diag"]
        require((d["stage"], d["code"], d["path"]) == ("bind", "source." + expected, path), result)
        lo, hi = d["span"]["start"], d["span"]["end"]
        data = bundle[path].encode()
        require(0 <= lo < hi <= len(data) and token.encode() in data[lo:hi], result)

    def with_field(field, ty, value, result, calls):
        source = change(state, "    amount int", f"    amount int\n    {field} {ty}")
        entry = change(main, "audit: 0", f"audit: 0, {field}: {value}")
        entry = change(entry, "p_audit: d.audit", f"p_audit: d.audit, p_{field}: d.{field}")
        check(SAMPLE, modules={STATE: source}, entry=change(entry, DETAIL, result), calls=calls)

    if case in ENTITY_ERRORS:
        path, old, new, code = ENTITY_ERRORS[case]
        check(code, modules={path: change(files[path], old, new)})
    elif case in ANNOTATION_ERRORS:
        path, old, new, code = ANNOTATION_ERRORS[case]
        check(code, modules={path: change(files[path], old, new)}, path=path,
              token="ct_entity" if path == MAKE else "ct_component")
    elif case == "sample":
        check(SAMPLE)
    elif case == "early":
        check(110812, entry=change(main, "d.step(2)", "d.step(0)"))
    elif case == "priority":
        check(161321, modules={RIGHT: change(right, POLICY, '"step", "-1", "normal"')})
    elif case == "equal-priority":
        # Beta is imported as A before Alpha as Z. Alpha must still go first.
        check(SAMPLE, modules={RIGHT: change(right, ", " + POLICY, "")})
    elif case == "replace":
        check(110802, modules={RIGHT: change(right, POLICY, '"step", "1", "replace"')})
    elif case == "higher":
        check(120901, modules={RIGHT: change(right, POLICY, '"step", "-1", "replace"')})
    elif case == "value-priority":
        update = change(state, '"normal", ""', '"normal", "", "score", "1", "normal"')
        check(681812, modules={STATE: update})
    elif case == "diamond-tie":
        # Both depend on Reading and Trace. A second typed edge to Reading
        # cannot change the number of distinct dependencies.
        a = change(left, "    mut fn", "    fn rank() int { return 1 }\n\n    mut fn")
        b = change(right, "    mut fn", "    fn rank() int { return 2 }\n\n    mut fn")
        b = change(b, "source Reading", "source Reading\n    more Reading")
        check("cte.ambiguous", modules={LEFT: a, RIGHT: b})
    elif case == "two-roots":
        # Without Bundle, the only score implementation comes from Reading.
        imports = "use z_left.Alpha\nuse z_right.Beta\n\n"
        m = imports + change(make[make.index(RULE):], ROOTS, '"Device", "Beta", "Alpha"')
        check(681812, modules={MAKE: m})
    elif case == "repeated-path":
        m = "use z_state.Reading\n" + change(make, ROOTS, ROOTS + ', "Reading"')
        check(SAMPLE, modules={MAKE: m})
    elif case == "root-subset":
        m = change(make, "z_top.Bundle", "z_left.Alpha")
        check(590901, modules={MAKE: m})
    elif case == "two-entities":
        m = make + '\n#[ct_entity("Other", "Root")]\npub type OtherRule {}\n'
        entry = "use b_make.Other\n" + change(main, DETAIL, """    var o = Other { amount: 1, bias: 2, audit: 0 }
    o.step(3)
    return o.score() * 10000 + d.get_amount() * 100 + d.audit""")
        check(141812, modules={MAKE: m}, entry=entry)
    elif case == "aliases":
        a = change(left, "as Meter", "as Probe")
        a = change(a, "meter Meter", "meter Probe")
        check(SAMPLE, modules={LEFT: a})
    elif case == "unrelated":
        extra = '\n#[ct_component("normal", "")]\npub type Unused { amount int }\n'
        check(SAMPLE, modules={STATE: state + extra})
    elif case == "separate-base":
        trace, reading = state.split("\n\n", 1)
        check(SAMPLE, modules={STATE: reading, "trace.at": trace + "\n"})
    elif case == "template":
        m = change(make, ROOTS, '"{type}Row", "Root"')
        check(SAMPLE, modules={MAKE: m, NEXT: snapshot.replace("Device", "RootRow")},
              entry=main.replace("Device", "RootRow"))
    elif case == "changed":
        original = check(SAMPLE)
        updated = check(302712, modules={RIGHT: change(right, "value * 2", "value * 3")})
        require(original != updated and check(SAMPLE) == original, "stale method or project identity")
    elif case == "expanded":
        with_field("width", "int", 5, "    if s.read_p_width() != 5 { return 0 }\n" + DETAIL, 7)
    elif case == "order":
        original = check(SAMPLE)
        files = dict(reversed(list(files.items())))
        require(original == check(SAMPLE), "file iteration order changed the project identity")
    elif case == "borrow-type":
        source = change(state, "    amount int", "    amount int\n    flag bool")
        bad = change(top, "amount bias", "amount bias flag")
        check("cte.ownership", modules={STATE: source, TOP: change(bad, "bias int", "bias int\n    flag int")})
    elif case == "readonly":
        check(SAMPLE, modules={LEFT: change(left, "    bias int", "    #[readonly]\n    bias int")})
    elif case == "bool":
        result = "    if s.read_p_active() {\n    " + DETAIL + "\n    }\n    return 0"
        with_field("active", "bool", "true", result, 7)
    elif case == "project-method":
        # Copy the selected score into a record with renamed fields.
        source = change(snapshot, "pub type", '#[ct_methods("read_score", "score")]\npub type')
        check(SAMPLE, modules={NEXT: source}, entry=change(main, "d.score()", "s.read_score()"))
    elif case == "all-rounds":
        # SeedRow drives the first write. The final read uses a second
        # imported projection of the generated entity.
        seed = '#[ct_fields("{type}Row", "r_{field}")]\npub type Seed { n int }\n'
        wire = """use a_next.Snapshot
#[ct_from("Snapshot", "Envelope", "e_{field}")]
#[ct_getters("decode_{field}")]
pub type WireRule {}
"""
        entry = "use seed.SeedRow\nuse wire.Envelope\n" + main
        entry = change(entry, "d.set_amount(4)", "let seed = SeedRow { r_n: 4 }\n    d.set_amount(seed.r_n)")
        entry = change(entry, DETAIL, """    let w = Envelope { e_p_amount: s.p_amount, e_p_bias: s.p_bias, e_p_audit: s.p_audit }
    return d.score() * 10000 + w.decode_e_p_amount() * 100 + w.decode_e_p_audit()""")
        check(SAMPLE, modules={"seed.at": seed, "wire.at": wire}, entry=entry)
    elif case in ("eight", "nine"):
        # Five original components include the implicit base.
        extra = 3 if case == "eight" else 4
        nodes = "".join(f'#[ct_component("normal", "")]\npub type Pad{i} {{}}\n' for i in range(extra))
        imports = "".join(f"use pads.Pad{i}\n" for i in range(extra))
        links = "".join(f"    pad{i} Pad{i}\n" for i in range(extra))
        check(SAMPLE if extra == 3 else "cte.budget",
              modules={TOP: imports + change(top, "    right A", links + "    right A"), "pads.at": nodes})
    elif case == "method-limit":
        # Two existing groups, independent of generated accessors.
        for count in (30, 31):
            methods = "".join(f"    fn metric{i}() int {{ return {i} }}\n" for i in range(count))
            source = change(top, "    fn score", methods + "    fn score")
            check(SAMPLE if count == 30 else "cte.budget", modules={TOP: source})
    elif case == "alias-duplicate":
        m = "use z_top.Bundle as Other\n" + change(make, ROOTS, ROOTS + ', "Other"')
        check("cte.duplicate", modules={MAKE: m})
    elif case == "overlap":
        m = change(make, RULE, '#[ct_from("Root", "Plain", "{field}")]\n' + RULE)
        check("cte.duplicate", modules={MAKE: m})
    elif case in ("fields-denied", "methods-denied"):
        # Isolate the entity itself from downstream ct_from permissions.
        files.pop(NEXT)
        if case == "fields-denied":
            check("cte.meta-capability", entry=SIMPLE, caps=(AV, BODIES))
        else:
            check("cte.method-capability", entry=SIMPLE, caps=(AV, META))
    elif case == "recovery":
        original = check(SAMPLE)
        check("cte.ownership", modules={STATE: change(state, '"base"', '"normal"')})
        require(check(SAMPLE) == original, "broken entity survived the failed request")
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-entities-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
