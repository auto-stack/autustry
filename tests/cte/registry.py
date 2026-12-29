"""Run one generated registry and runtime lifecycle case with a prebuilt AV worker."""
from probe import AV, META, ROOT, START, change, require, send
from bodies import BODIES, CAPS
from methods import project_hash
import argparse
import json
from pathlib import Path
import tempfile
from time import perf_counter

REG = "a_registry.at"
TYPES = "y_types.at"
PARTS = "z_parts.at"
HISTORY = "4=pulse 7=old 19=alarm"
PULSE = '"Pulse", "pulse meter"'
ALARM = '"Alarm", "alarm siren"'
# Pulse ticks yield 1, 23, 67. The replacement gets only its first tick.
# Alarm starts at 2, then ticks three times to 17.
SAMPLE = 670117
# One mutation of the real declaration. Every rejection must precede execution.
INVALID = {
    "id-negative": (HISTORY, "-1=pulse 19=alarm", "cte.registry"),
    "id-large": (HISTORY, "256=pulse 19=alarm", "cte.registry"),
    "id-noncanonical": (HISTORY, "04=pulse 19=alarm", "cte.registry"),
    "id-missing": (HISTORY, "19=alarm", "cte.registry"),
    "id-empty": (HISTORY, "", "cte.registry"),
    "id-conflict": (HISTORY, "4=pulse 4=old 19=alarm", "cte.duplicate"),
    "key-conflict": (HISTORY, "4=pulse 7=pulse 19=alarm", "cte.duplicate"),
    "key-syntax": (HISTORY, "4=pulse 7=old-key 19=alarm", "cte.registry"),
    "key-empty": ("pulse meter", "", "cte.registry"),
    "alias-conflict": ("alarm siren", "alarm meter", "cte.duplicate"),
    "alias-retired": ("alarm siren", "alarm old", "cte.duplicate"),
    "alias-primary": ("pulse meter", "pulse alarm", "cte.duplicate"),
    "alias-illegal": ("pulse meter", "pulse 1meter", "cte.registry"),
    "alias-budget": ("pulse meter", "pulse a b c d e f g h", "cte.budget"),
    "name-budget": ("pulse meter", "pulse " + "a" * 124, "cte.budget"),
    "same-type": ('"Alarm"', '"Pulse"', "cte.duplicate"),
    "missing-import": ('"Alarm"', '"Absent"', "cte.registry"),
    "wrong-arity": (ALARM, '"Alarm"', "attribute-argument"),
    "non-literal": (ALARM, '"Alarm", 2', "attribute-argument"),
    "type-budget": (ALARM, ", ".join([ALARM] * 8), "cte.budget"),
    "not-empty": ("SlotRule {}", "SlotRule { value int }", "cte.record"),
    "mixed": ("pub type", '#[ct_getters("get_{field}")]\npub type', "cte.record"),
}
EXTRA = (
    "nominal", "projection", "hook-signature", "field-auth", "method-auth",
    "name-bound", "bool-initial", "extended", "reg-recovery", "two-aliases",
)
CASES = (
    *INVALID, *EXTRA,
    "sample", "order", "reorder", "aliases", "lookup", "unknown", "retire", "bounds",
    "invalid", "factory", "inactive", "repeat", "reenter", "dispatch", "no-hooks",
    "early", "priority", "changed", "tickets", "full", "rejected", "overflow",
    "middle", "reuse", "clear", "recovery",
)


def slot(body):
    return "use a_registry.Slot\nfn main() int {\n" + body + "\n}\n"


def world(body):
    return "use manager.World\nfn main() int {\n    var w = World.empty()\n" + body + "\n}\n"


def exercise(case, worker, root):
    directory = ROOT / "registry"
    files = {p.name: p.read_text(encoding="utf-8") for p in sorted(directory.glob("*.at"))}
    main = files.pop("main.at")
    reg, parts = files[REG], files[PARTS]

    def check(expected, *, entry=main, modules=None, caps=CAPS, calls=52, path=REG, token="ct_registry"):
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

    if case in INVALID:
        before, after, code = INVALID[case]
        check(code, modules={REG: change(reg, before, after)})
    elif case in ("nominal", "projection"):
        source = files[TYPES].split('#[ct_entity("Alarm"')[0]
        if case == "nominal":
            source += "pub type Alarm { level int }\n"
        else:
            source += '#[ct_from("Buzzer", "Alarm", "{field}")]\npub type Rule {}\n'
        check("cte.registry", modules={TYPES: source})
    elif case == "hook-signature":
        source = change(parts, "mut fn add() void {\n        self.level = self.level + 2",
                        "fn add() int {\n        return self.level")
        check("cte.method", modules={PARTS: source})
    elif case == "field-auth":
        check("cte.meta-capability", caps=(AV, BODIES))
    elif case == "method-auth":
        check("cte.method-capability", caps=(AV, META))
    elif case == "name-bound":
        key = "a" * 123
        source = change(reg, "4=pulse", "4=" + key)
        source = change(source, "pulse meter", key + " meter a-b c d e f g")
        check(4, calls=2, entry=slot('    return Slot.create(Slot.id_for("a-b")).kind'),
              modules={REG: source})
    elif case == "bool-initial":
        source = change(parts, "level int", "#[readonly]\n    visible bool\n    level int")
        check(1, calls=1, entry=slot("""
    let x = Slot.create(19)
    if x.data_alarm.visible { return 0 }
    return 1"""), modules={PARTS: source})
    elif case == "extended":
        # A third entity is appended without changing either previous ID.
        source = change(reg, HISTORY, HISTORY + " 20=echo")
        source = 'use y_types.Echo\n' + change(source, ALARM, ALARM + ', "Echo", "echo"')
        types = files[TYPES] + '\n#[ct_entity("Echo", "Buzzer")]\npub type Extra {}\n'
        check(721, calls=7, modules={REG: source, TYPES: types}, entry=slot("""
    var x = Slot.create(Slot.id_for("echo"))
    x.add()
    x.update()
    return x.data_echo.level * 100 + x.class_id() + 1"""))
    elif case == "reg-recovery":
        original = check(SAMPLE)
        check("cte.duplicate", modules={REG: change(reg, "alarm siren", "alarm old")})
        require(original == check(SAMPLE), "failed registry polluted the next request")
    elif case == "two-aliases":
        source = 'use y_types.Pulse as Signal\n' + change(reg, '"Alarm"', '"Signal"')
        check("cte.duplicate", modules={REG: source})
    elif case == "sample":
        check(SAMPLE)
    elif case == "order":
        original = check(SAMPLE)
        files = dict(reversed(list(files.items())))
        require(original == check(SAMPLE), "file iteration order changed the project identity")
    elif case == "reorder":
        source = change(reg, HISTORY, "19=alarm 4=pulse 7=old")
        source = change(source, PULSE + ", " + ALARM, ALARM + ", " + PULSE)
        check(SAMPLE, modules={REG: source})
    elif case == "aliases":
        source = change(reg, "use y_types.Pulse", "use y_types.Pulse as Signal")
        check(SAMPLE, modules={REG: change(source, '"Pulse"', '"Signal"')})
    elif case == "lookup":
        check(1, calls=6, entry=slot("""
    if Slot.registered(4) == false { return 0 }
    if Slot.registered(19) == false { return 0 }
    if Slot.id_for("pulse") != 4 { return 0 }
    if Slot.id_for("meter") != 4 { return 0 }
    if Slot.id_for("alarm") != 19 { return 0 }
    if Slot.id_for("siren") != 19 { return 0 }
    return 1"""))
    elif case == "unknown":
        check(1, calls=6, entry=slot("""
    if Slot.registered(7) { return 0 }
    if Slot.registered(5) { return 0 }
    if Slot.id_for("old") != 0 - 1 { return 0 }
    if Slot.id_for("missing") != 0 - 1 { return 0 }
    if Slot.id_for("Pulse") != 0 - 1 { return 0 }
    if Slot.id_for("") != 0 - 1 { return 0 }
    return 1"""))
    elif case == "retire":
        retired = change(reg, ", " + ALARM, "")
        check(4, calls=4, modules={REG: retired}, entry=slot("""
    if Slot.registered(19) { return 0 }
    if Slot.id_for("alarm") != 0 - 1 { return 0 }
    if Slot.id_for("siren") != 0 - 1 { return 0 }
    return Slot.id_for("meter")"""))
        check(SAMPLE)
    elif case == "bounds":
        source = change(reg, HISTORY, "0=pulse 7=old 255=alarm")
        check(255, calls=6, modules={REG: source}, entry=slot("""
    let a = Slot.create(Slot.id_for("meter"))
    let b = Slot.create(Slot.id_for("alarm"))
    if a.class_id() != 0 { return 0 }
    return b.class_id()"""))
    elif case == "invalid":
        for kind in ("0 - 1", "7", "8", "256"):
            entry = slot("""
    var x = Slot.create(INVALID)
    x.add()
    if x.is_added() { return 0 }
    x.update()
    x.remove()
    if x.class_id() != 0 - 1 { return 0 }
    return 1 + x.data_pulse.starts + x.data_pulse.ticks + x.data_pulse.stops + x.data_alarm.level""")
            check(1, calls=6, entry=change(entry, "INVALID", kind))
    elif case == "factory":
        check(19, calls=3, entry=slot("""
    let x = Slot.create(19)
    if x.is_added() { return 0 }
    if x.data_alarm.level != 0 { return 0 }
    if x.data_pulse.value != 0 { return 0 }
    return x.class_id()"""))
    elif case == "inactive":
        check(1, calls=4, entry=slot("""
    var x = Slot.create(4)
    x.update()
    x.remove()
    if x.is_added() { return 0 }
    return 1 + x.data_pulse.ticks + x.data_pulse.stops"""))
    elif case == "repeat":
        check(1111, calls=12, entry=slot("""
    var x = Slot.create(4)
    x.add()
    x.add()
    if x.is_added() == false { return 0 }
    x.update()
    x.remove()
    x.remove()
    x.update()
    if x.is_added() { return 0 }
    let p = x.data_pulse
    return p.starts * 1000 + p.ticks * 100 + p.stops * 10 + p.value"""))
    elif case == "reenter":
        check(2123, calls=11, entry=slot("""
    var x = Slot.create(4)
    x.add()
    x.update()
    x.remove()
    x.add()
    x.update()
    let p = x.data_pulse
    return p.starts * 1000 + p.stops * 100 + p.value"""))
    elif case == "dispatch":
        check(15, calls=7, entry=slot("""
    var x = Slot.create(19)
    x.add()
    x.update()
    x.remove()
    if x.data_pulse.starts != 0 { return 0 }
    if x.data_pulse.ticks != 0 { return 0 }
    if x.data_pulse.stops != 0 { return 0 }
    return x.data_alarm.level"""))
    elif case == "no-hooks":
        source = parts[:parts.index("pub type Buzzer")] + "pub type Buzzer { level int }\n"
        check(1, calls=6, modules={PARTS: source}, entry=slot("""
    var x = Slot.create(19)
    x.add()
    if x.is_added() == false { return 0 }
    x.update()
    x.remove()
    if x.is_added() { return 0 }
    return 1 + x.data_alarm.level"""))
    elif case == "early":
        # A return in Counter on the first tick must not skip Amplifier.
        check(123, calls=7, entry=slot("""
    var x = Slot.create(4)
    x.add()
    x.update()
    let first = x.data_pulse.value
    x.update()
    return first * 100 + x.data_pulse.value"""))
    elif case == "priority":
        source = change(parts, '"update", "1"', '"update", "-1"')
        check(370117, modules={PARTS: source})
    elif case == "changed":
        original = check(SAMPLE)
        source = change(parts, "self.value * 2", "self.value * 3")
        require(original != check(1330117, modules={PARTS: source}), "stale component body")
        require(original == check(SAMPLE), "failed to restore the original registry")
    elif case == "tickets":
        check(123, calls=19, entry=world("""
    w.spawn(4)
    w.spawn(4)
    w.spawn(19)
    return w.tickets[0] * 100 + w.tickets[1] * 10 + w.tickets[2]"""))
    elif case == "full":
        check(37, calls=28, entry=world("""
    w.spawn(4)
    w.spawn(4)
    w.spawn(19)
    w.spawn(4)
    if w.last != 0 { return 0 }
    w.tick()
    return w.serial * 10 + w.slots[2].data_alarm.level"""))
    elif case == "rejected":
        check(11, calls=18, entry=world("""
    w.spawn(4)
    w.spawn(7)
    if w.last != 0 { return 0 }
    w.spawn(256)
    w.despawn(0)
    w.despawn(0 - 1)
    w.tick()
    if w.last != 0 { return 0 }
    return w.serial * 10 + w.slots[0].data_pulse.value"""))
    elif case == "overflow":
        check(1, calls=7, entry=world("""
    w.serial = 2147483647
    w.spawn(4)
    w.tick()
    if w.serial != 2147483647 { return 0 }
    if w.last != 0 { return 0 }
    return 1 + w.tickets[0]"""))
    elif case == "middle":
        check(11, calls=28, entry=world("""
    w.spawn(4)
    w.spawn(19)
    let middle = w.last
    w.spawn(4)
    w.despawn(middle)
    w.despawn(middle)
    w.tick()
    if w.tickets[1] != 0 { return 0 }
    if w.slots[1].data_alarm.level != 10 { return 0 }
    return w.slots[0].data_pulse.value * 10 + w.slots[2].data_pulse.value"""))
    elif case == "reuse":
        check(27, calls=24, entry=world("""
    w.spawn(4)
    let first = w.last
    w.tick()
    w.despawn(first)
    w.spawn(19)
    w.despawn(first)
    w.tick()
    if w.slots[0].data_pulse.ticks != 0 { return 0 }
    return w.tickets[0] * 10 + w.slots[0].data_alarm.level"""))
    elif case == "clear":
        check(31, calls=34, entry=world("""
    w.spawn(4)
    let old = w.last
    w.spawn(19)
    w.clear()
    w.clear()
    w.tick()
    if w.slots[0].data_pulse.stops != 1 { return 0 }
    if w.slots[1].data_alarm.level != 10 { return 0 }
    if w.tickets[1] != 0 { return 0 }
    w.spawn(4)
    w.despawn(old)
    w.tick()
    return w.tickets[0] * 10 + w.slots[0].data_pulse.value"""))
    elif case == "recovery":
        original = check(SAMPLE)
        broken = change(parts, '"normal", "value"', '"normal", ""')
        check("cte.duplicate", modules={PARTS: broken}, path=TYPES, token="ct_entity")
        require(original == check(SAMPLE), "failed entity remained in the registry")
    else:
        raise AssertionError(case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", type=Path, required=True)
    parser.add_argument("--case", choices=CASES, required=True)
    args = parser.parse_args()
    binary = args.worker.resolve(strict=True)
    require(binary.is_file(), "provide a prebuilt worker")
    with tempfile.TemporaryDirectory(prefix="autustry-registry-") as folder:
        ready = perf_counter()
        exercise(args.case, binary, Path(folder))
        checked = perf_counter()
    end = perf_counter()
    print(json.dumps(dict(case=args.case, prep=ready-START, checks=checked-ready,
                          cleanup=end-checked, total=end-START)))
    require(end - START <= 10, "case over 10 seconds")
