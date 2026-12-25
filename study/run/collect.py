"""Puts all numbers of the evaluations into one list: key, value, file.

usage: collect.py ROOT OUT FILE [FILE ...]      (files are given relative to ROOT)
"""
import json
import sys


def leaves(key, value):
    """The single numbers and words inside a nested value, each with its full key."""
    if isinstance(value, dict):
        for name in value:
            yield from leaves(f"{key} | {name}" if key else str(name), value[name])
    elif isinstance(value, list) and any(isinstance(v, (dict, list)) for v in value):
        for n, inner in enumerate(value):
            yield from leaves(f"{key} | {n}", inner)
    else:
        yield key, value


def main(root, out, files):
    rows = []
    for name in files:
        with open(f"{root}/{name}", encoding="utf-8") as f:
            rows += [{"key": key, "value": value, "file": name} for key, value in leaves("", json.load(f))]
    with open(out, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n")
    print(len(rows), "numbers from", len(files), "files")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
