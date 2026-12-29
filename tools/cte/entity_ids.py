"""Append or check one batch of ct_registry IDs. Only stdout receives the result."""

import argparse
from pathlib import Path
import re


# Match the compiler's primary keys, reserving five bytes for "data_".
KEY = re.compile(r"[A-Za-z][A-Za-z0-9_]{0,122}")
NUMBER = re.compile(r"0|[1-9][0-9]{0,2}")
CAPACITY = 256


def read_ledger(path):
    data = path.read_bytes()
    if len(data) > CAPACITY * 129:
        raise ValueError(f"{path}: ledger too large")
    mapping = {}
    occupied = set()
    for token in re.findall(r"[^ \t\r\n\f]+", data.decode("ascii")):
        number, _, key = token.partition("=")
        if not NUMBER.fullmatch(number) or int(number) >= CAPACITY or not KEY.fullmatch(key):
            raise ValueError(f"{path}: invalid id=key {token!r}")
        index = int(number)
        if key in mapping or index in occupied:
            raise ValueError(f"{path}: duplicate ID or key {token!r}")
        mapping[key] = index
        occupied.add(index)
    return mapping


def append(history, names):
    result = history.copy()
    first = max(history.values(), default=-1) + 1
    for index, key in enumerate(sorted(names), first):
        if not KEY.fullmatch(key) or key in result:
            raise ValueError(f"invalid or reserved key {key!r}")
        if index >= CAPACITY:
            raise ValueError("ID space exhausted")
        result[key] = index
    return result


def check(history, proposed):
    # Inactive keys stay in history. Only the newest batch is sorted by name.
    for key, index in history.items():
        if proposed.get(key) != index:
            raise ValueError(f"lost or reassigned historical entry {index}={key}")
    expected = append(history, proposed.keys() - history.keys())
    if proposed != expected:
        raise ValueError("new IDs must follow the historical maximum in ASCII key order")
    return proposed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path, required=True, help="previous ledger (empty to start)")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--add", nargs="+", metavar="KEY", help="new primary keys only")
    mode.add_argument("--check", type=Path, metavar="PATH", help="candidate ledger for one batch")
    args = parser.parse_args()
    try:
        history = read_ledger(args.history)
        if args.add:
            result = append(history, args.add)
        else:
            result = check(history, read_ledger(args.check))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(" ".join(f"{result[key]}={key}" for key in sorted(result, key=result.get)))


if __name__ == "__main__":
    main()
