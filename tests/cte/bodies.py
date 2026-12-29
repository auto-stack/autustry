"""Check one AST projection or write-back case with a prebuilt AV worker."""

from probe import AV, META, ROOT, START, change, require, send
from methods import project_hash
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter


BODIES = "cte.meta.methods/v1"
CAPS = (AV, META, BODIES)
FIELDS = (AV, META)
VIEW = """#[ct_fields("Row", "r_{field}")]
#[ct_methods("project", "measure")]
type Pair {
    x int
    y int
    fn measure(bias int) int { return self.x * 10 - self.y + bias }
    fn alternate(k int) int { return self.x + self.y * k }
}
fn main() int {
    let row = Row { r_x: 6, r_y: 7 }
    return row.project(4)
}
"""
WRITE = """#[ct_fields("Row", "r_{field}")]
#[ct_setters("set_{index}_{field}")]
#[ct_getters("get_{field}")]
type Pair {
    #[readonly]
    fixed int
    x int
    y int
}
fn main() int {
    var row = Row { r_fixed: 1, r_x: 6, r_y: 7 }
    row.set_1_r_x(4)
    row.set_2_r_y(8)
    return row.r_fixed * 100 + row.get_r_x() * 10 + row.r_y
}
"""
LOCAL = """#[ct_fields("Row", "r_{field}", "Packet", "p_{index}")]
#[ct_methods("apply", "advance", "twice")]
type Input {
    x int
    y int
    mut fn advance() { self.x = self.x + self.y }
    mut fn twice() void { self.y = self.x * 2 }
}
fn main() int {
    var p = Packet { p_0: 2, p_1: 5 }
    p.apply()
    return p.p_0 * 100 + p.p_1
}
"""
NESTED = """#[ct_fields("Row", "r_{field}")]
#[ct_setters("set_{field}")]
type Input { payload Payload }
type Payload { grams int }
fn main() int {
    var p = Row { r_payload: Payload { grams: 12 } }
    p.set_r_payload(Payload { grams: 34 })
    return p.r_payload.grams
}
"""
MANUAL = """type Row {
    x int
    mut fn set_x(value int) void { self.x = value }
}
fn main() int {
    var row = Row { x: 3 }
    row.set_x(true)
    return row.x
}
"""
# Each change designates exactly one source location and the expected error.
VIEW_ERRORS = {
    "literal": ('"project"', '"{type}"', "cte.name"),
    "missing": ('"measure"', '"absent"', "cte.method"),
    "repeat": ('"measure"', '"measure", "measure"', "cte.duplicate"),
    "competing": ('"measure"', '"measure", "alternate"', "cte.method"),
    "field-clash": ('"project"', '"r_y"', "cte.duplicate"),
    "wrong-argument": ('"measure"', '42', "attribute-argument"),
    "empty-list": (', "measure"', '', "attribute-argument"),
    "too-many": ('"measure"', ', '.join(f'"f{i}"' for i in range(9)), "cte.budget"),
    "over-depth": ("self.x * 10", "self.x" + " + 1" * 30, "cte.budget"),
    "call": ("self.x * 10", "self.alternate(2)", "cte.method"),
    "control": ("return self.x * 10", "if true { return 1 }\n return self.x * 10", "cte.method"),
    "two-args": ("bias int", "bias int, other int", "cte.method"),
    "orphan": ('#[ct_fields("Row", "r_{field}")]', "", "cte.record"),
    "foreign": ("self.x * 10", "undeclared", "cte.method"),
}
SETTER_ERRORS = {
    "setter-name": ("set_{index}_{field}", "i64", "cte.name"),
    "setter-arity": ('"set_{index}_{field}"', '"a", "b"', "attribute-argument"),
    "setter-field": ("set_{index}_{field}", "{field}", "cte.duplicate"),
    "setter-getter": ("set_{index}_{field}", "get_{field}", "cte.duplicate"),
    "setter-same": ("set_{index}_{field}", "write", "cte.duplicate"),
}
PACKAGE_ERRORS = {
    "missing-import-method": ('"update"', '"increase"', "cte.method", "ct_methods"),
    "setter-method": ('"apply"', '"write_0_p_r_amount"', "cte.duplicate", "ct_methods"),
    "getter-method": ('"apply"', '"read_p_r_amount"', "cte.duplicate", "ct_methods"),
    "setter-import": ('"write_{index}_{field}"', '"{field}"', "cte.duplicate", "ct_setters"),
}
CASES = (
    "sample", "reverse", "changed", "renamed", "single", "select", "nested",
    "local", "view", "readonly", "immutable", "wrong-value", "no-setters",
    "setter-only", "no-body", "no-fields", "denied", "restore", "retry",
    "bad-signature", "mixed", "readonly-input", "depth", "local-missing",
    "eight", "arg-alias", "view-no-arg", "boolean", "setter-denied", "setter-import-readonly",
    *VIEW_ERRORS, *SETTER_ERRORS, *PACKAGE_ERRORS,
)


def exercise(case, worker, root):
    directory = ROOT / "bodies"
    main = (directory / "main.at").read_text(encoding="utf-8")
    counter = (directory / "z_counter.at").read_text(encoding="utf-8")
    output = (directory / "a_output.at").read_text(encoding="utf-8")

    def package(first=counter, second=output):
        return {"a_output.at": second, "z_counter.at": first}

    def check(source, expected, calls=0, *, caps=CAPS, files=None, token=None,
              path="main.at", stage="bind"):
        row = send(worker, root / "store", source, caps, files=files)
        counts = row["counters"]
        require((counts["ct_execute"], counts["ct_hits"], counts["runtime_calls"])
                == (0, 0, calls), row)
        if files is not None:
            require(row["source_hash"] == project_hash(source, files), row)
        if token is None:
            require(row["outcome"] == "success" and row["channel"] == "value"
                    and row["diag"] is None and type(row["value"]) is int
                    and row["value"] == expected, row)
            return row["source_hash"]
        require(row["outcome"] == "diag" and row["value"] is None, row)
        d = row["diag"]
        require((d["stage"], d["code"], d["path"]) == (stage, expected, path), row)
        data = (source if path == "main.at" else files[path]).encode()
        start, end = d["span"]["start"], d["span"]["end"]
        require(0 <= start < end <= len(data) and token.encode() in data[start:end], row)

    if case in VIEW_ERRORS:
        a, b, code = VIEW_ERRORS[case]
        check(change(VIEW, a, b), "source." + code, token="ct_methods")
    elif case in SETTER_ERRORS:
        a, b, code = SETTER_ERRORS[case]
        check(change(WRITE, a, b), "source." + code, token="ct_setters", caps=FIELDS)
    elif case in PACKAGE_ERRORS:
        a, b, code, token = PACKAGE_ERRORS[case]
        check(main, "source." + code, files=package(second=change(output, a, b)),
              token=token, path="a_output.at")
    elif case == "sample":
        check(main, 209, 4, files=package())
    elif case == "reverse":
        rev = change(counter, '"increase", "scale"', '"scale", "increase"')
        check(main, 159, 4, files=package(rev))
    elif case == "changed":
        old = check(main, 209, 4, files=package())
        fresh = change(counter, "+ self.offset", "- self.offset")
        new = check(main, 89, 4, files=package(fresh))
        require(new != old and old == check(main, 209, 4, files=package()), (new, old))
    elif case == "renamed":
        fresh = counter.replace("amount", "total").replace("delta", "value")
        check(main.replace("amount", "total"), 209, 4, files=package(fresh))
    elif case == "single":
        check(WRITE, 148, 3, caps=FIELDS)
    elif case == "nested":
        check(NESTED, 34, 1, caps=FIELDS)
    elif case == "select":
        check(change(VIEW, '"measure"', '"alternate"'), 34, 1)
    elif case == "local":
        check(LOCAL, 714, 1)
    elif case == "view":
        check(VIEW, 57, 1)
    elif case == "readonly":
        check(change(WRITE, "set_1_r_x", "set_0_r_fixed"), "source.undefined",
              token="set_0_r_fixed", caps=FIELDS)
    elif case == "immutable":
        check(change(WRITE, "var row", "let row"), "verify.immutable-write",
              token="row", stage="verify", caps=FIELDS)
    elif case == "wrong-value":
        # Both handwritten and generated setters reject the call at verification.
        check(MANUAL, "verify.type-mismatch", token="row.set_x(true)", stage="verify", caps=(AV,))
        check(change(MANUAL, "true", "4"), 4, 1, caps=(AV,))
        check(change(WRITE, "set_1_r_x(4)", "set_1_r_x(true)"), "verify.type-mismatch",
              token="row.set_1_r_x(true)", stage="verify", caps=FIELDS)
    elif case == "no-setters":
        text = change(WRITE, '#[ct_setters("set_{index}_{field}")]', "")
        check(text, "source.undefined", token="set_1_r_x", caps=FIELDS)
    elif case == "setter-only":
        text = change(WRITE, '#[ct_getters("get_{field}")]', "")
        check(change(text, "get_r_x()", "r_x"), 148, 2, caps=FIELDS)
    elif case == "no-body":
        text = change(output, '#[ct_methods("apply", "update")]', "")
        check(main, "source.undefined", token="apply", files=package(second=text))
    elif case == "no-fields":
        check(VIEW, "source.cte.meta-capability", token="ct_fields", caps=(AV, BODIES))
    elif case == "denied":
        check(VIEW, "source.cte.method-capability", token="ct_methods", caps=FIELDS)
    elif case == "restore":
        check(main, 209, 4, files=package())
        check(main, "source.cte.method-capability", token="ct_methods",
              caps=FIELDS, path="a_output.at", files=package())
        check(main, 209, 4, files=package())
    elif case == "retry":
        failed = change(counter, '"scale"', '"absent"')
        check(main, "source.cte.method", token="ct_methods", path="z_counter.at",
              files=package(failed))
        check(main, 209, 4, files=package())
    elif case == "bad-signature":
        text = change(counter, "scale(factor int)", "scale()").replace("* factor", "* 2")
        check(main, "source.cte.method", token="ct_methods", path="z_counter.at",
              files=package(text))
    elif case == "mixed":
        text = change(VIEW, '"measure"', '"measure", "reset"')
        text = change(text, "    x int", "    x int\n    mut fn reset(k int) { self.x = k }")
        check(text, "source.cte.method", token="ct_methods")
    elif case == "readonly-input":
        text = change(LOCAL, "    y int", "    #[readonly]\n    y int")
        check(text, "source.cte.method", token="ct_methods")
    elif case == "depth":
        # Root depth 1, 31 binary operators plus the initial field leaf.
        text = change(VIEW, "self.x * 10 - self.y + bias", "self.x" + " + 1" * 31)
        check(text, 37, 1)
    elif case == "eight":
        names = [f"step{i}" for i in range(8)]
        # All eight sources participate. One call to the generated method.
        names_arg = ", ".join(f'"{name}"' for name in names)
        declarations = "\n".join(
            f"    mut fn {name}() void {{ self.x = self.x + {i} }}"
            for i, name in enumerate(names, 1)
        )
        text = change(LOCAL, '"advance", "twice"', names_arg)
        check(change(text, "    x int", "    x int\n" + declarations), 3805, 1)
    elif case == "arg-alias":
        # The projected parameter and a field share their spelling.
        text = change(VIEW, '"r_{field}"', '"{field}"').replace("self.x", "self.value")
        text = change(text, "    x int", "    value int").replace("r_x:", "value:")
        check(change(text, "r_y:", "y:"), 57, 1)
    elif case == "view-no-arg":
        text = change(VIEW, "bias int", "").replace(" + bias", "")
        check(change(text, "project(4)", "project()"), 53, 1)
    elif case == "boolean":
        text = change(WRITE, "    x int", "    x bool").replace("r_x: 6", "r_x: false")
        text = change(text, "set_1_r_x(4)", "set_1_r_x(true)")
        text = change(text, "    return row.r_fixed * 100 + row.get_r_x() * 10 + row.r_y",
                      "    if row.get_r_x() { return row.r_y }\n    return 0")
        check(text, 8, 3, caps=FIELDS)
    elif case == "setter-denied":
        check(WRITE, "source.cte.meta-capability", token="ct_fields", caps=(AV,))
    elif case == "setter-import-readonly":
        bad = change(main, "write_0_p_r_amount", "write_1_p_r_offset")
        check(bad, "source.undefined", token="write_1_p_r_offset", files=package())
    elif case == "local-missing":
        check(change(LOCAL, '"advance"', '"gone"'), "source.cte.method", token="ct_methods")
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-bodies-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
