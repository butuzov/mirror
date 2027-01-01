#!/usr/bin/env -S uv run --script

# /// script
# dependencies = [   ]
# ///

import json
import os
from subprocess import PIPE, Popen


def version(gobinary):
    with Popen([gobinary, "version"], stdout=PIPE) as proc:
        return proc.stdout.read().decode()


def packages(gobinary):
    with Popen([gobinary, "list", "std"], stdout=PIPE) as proc:
        return map(lambda x: x, proc.stdout.read().decode().split("\n"))


def exports(pkg: str) -> list[str]:
    return []


class Parse:
    def __init__(self, path: str, doc: str):
        self._pkg_path = path
        self._pkg_name = os.path.basename(path)
        self._parse(doc)

    def datas(self) -> list[str]:
        return self._datas

    def funcs(self) -> list[str]:
        return self._funcs

    def _parse(self, txt):
        self._funcs, self._datas = [], []
        for line in txt.split("\n"):
            m = line.split()
            if len(m) <= 1:
                continue

            if m[0] == "type" and m[1][0].isupper():
                last_type = m[1]
                continue

            prefix = "func"
            if line.startswith("func"):
                self._funcs.append((self._pkg_path, line.replace(f"{prefix} ", f"{self._pkg_name}.")))
                continue

            prefix = "    func"
            if line.startswith(prefix):
                self._datas.append(
                    (self._pkg_path, line.replace(f"{prefix} ", f"{self._pkg_name}.{last_type}."))
                )
                continue


def get_exported(gobinary):
    exported = []
    for i in packages(gobinary):
        if "vendor" in i:
            continue
        if "internal" in i:
            continue
        if not i:
            continue

        with Popen([gobinary, "doc", "-short", i], stdout=PIPE) as proc:
            pkg = Parse(i, proc.stdout.read().decode())

        exported.extend(pkg.funcs())
        exported.extend(pkg.datas())

    return exported


def save(version, data):
    with open(f"go{version}.json", "w") as f:
        json.dump(data, f)


def main():
    for i in range(23, 29):
        save(f"1.{i}", get_exported(f"./go1.{i}/bin/go"))


if __name__ == "__main__":
    main()
