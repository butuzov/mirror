#!/usr/bin/env python3
"""Compare two standard-library function inventories and write Markdown."""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


def load_functions(path):
    with path.open(encoding="utf-8") as file:
        rows = json.load(file)
    if not isinstance(rows, list):
        raise ValueError(f"{path}: expected a list of [package, signature] entries")
    functions = {}
    for row in rows:
        if (not isinstance(row, list) or len(row) != 2
                or not all(isinstance(item, str) for item in row) or "(" not in row[1]):
            raise ValueError(f"{path}: invalid function entry: {row!r}")
        package, signature = row
        key = (package, signature.split("(", 1)[0])
        if key in functions:
            raise ValueError(f"{path}: duplicate function identity: {key}")
        functions[key] = signature
    return functions


def name_key(key):
    package, qualified_name = key
    name = qualified_name.rsplit(".", 1)[-1]
    # Generic type parameters are not part of the function's name.
    name = name.split("[", 1)[0]
    name = re.sub(r"(?:InString|String|Bytes)$", "", name)
    return ("bytes/strings" if package in {"bytes", "strings"} else package, name)


def code(value):
    # Markdown code spans can contain pipes and even backticks in signatures.
    ticks = "`" * (max((len(m.group()) for m in re.finditer(r"`+", value)), default=0) + 1)
    return f"{ticks}{value.replace('|', '&#124;')}{ticks}"


def render_report(old_path, new_path, old, new):
    added = sorted(new.keys() - old.keys())
    changed = sorted(key for key in old.keys() & new.keys() if old[key] != new[key])
    removed = old.keys() - new.keys()
    candidates = defaultdict(list)
    for key, signature in new.items():
        candidates[name_key(key)].append((key, signature))

    lines = [f"# API comparison: {old_path.name} → {new_path.name}", "",
             f"{len(added)} added, {len(changed)} changed, {len(removed)} removed.", "",
             "Results reflect the supplied inventories; verify their completeness against Go documentation.", "",
             "## Possible string/byte counterparts", "",
             "Name-based hints only; check signatures, behavior, and return types before treating them as mirrors.", ""]
    matches = []
    for key in added:
        signature = new[key]
        for other_key, other in candidates[name_key(key)]:
            if other_key == key:
                continue
            if other_key in added and other_key < key:
                continue
            if key[0] == other_key[0] and key[1].rsplit(".", 1)[0] != other_key[1].rsplit(".", 1)[0]:
                continue
            if not (("[]byte" in signature and "string" in other)
                    or ("string" in signature and "[]byte" in other)):
                continue
            matches.append((key, signature, other_key, other))
    if matches:
        lines += ["| Added function | Possible counterpart |", "| --- | --- |"]
        for key, signature, other_key, other in matches:
            label = "new" if other_key in added else "existing"
            lines.append(f"| {code(key[0])}: {code(signature)} | {code(other_key[0])}: {code(other)} ({label}) |")
    else:
        lines.append("No likely counterparts found.")

    lines += ["", "## New functions", ""]
    if not added:
        lines.append("No functions added.")
    for package in sorted({key[0] for key in added}):
        lines += [f"### {code(package)}", ""]
        lines.extend(f"- {code(new[key])}" for key in added if key[0] == package)
        lines.append("")
    if changed:
        lines += ["## Changed signatures", "", "These symbols already existed; they are not counted as new functions.", ""]
        for key in changed:
            lines += [f"- {code(key[0])}: {code(old[key])} → {code(new[key])}"]
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="older JSON inventory")
    parser.add_argument("new", type=Path, help="newer JSON inventory")
    parser.add_argument("-o", "--output", type=Path, help="write Markdown to a file instead of stdout")
    args = parser.parse_args()
    try:
        report = render_report(args.old, args.new, load_functions(args.old), load_functions(args.new))
        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            sys.stdout.write(report)
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")


if __name__ == "__main__":
    main()
