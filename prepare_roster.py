#!/usr/bin/env python3
"""Export class/name roster hashes for the static practice site."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

from openpyxl import load_workbook


def normalize(value: object) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(value))).strip().lower()


def main() -> None:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Prepare a privacy-reduced student whitelist.")
    parser.add_argument("--input", type=Path, default=here.parent / "data" / "学生名单.xlsx")
    parser.add_argument("--output", type=Path, default=here / "students.json")
    args = parser.parse_args()

    workbook = load_workbook(args.input, read_only=True, data_only=True)
    sheet = workbook.active
    rows = sheet.iter_rows(values_only=True)
    headers = next(rows, None)
    if not headers:
        raise SystemExit("The workbook is empty.")

    header_names = [normalize(value) for value in headers]
    try:
        class_col = next(i for i, name in enumerate(header_names) if "班级" in name)
        name_col = next(i for i, name in enumerate(header_names) if "姓名" in name)
    except StopIteration as exc:
        raise SystemExit("Could not find columns containing 班级 and 姓名.") from exc

    hashes: set[str] = set()
    for row in rows:
        if len(row) <= max(class_col, name_col):
            continue
        class_name, student_name = row[class_col], row[name_col]
        if class_name is None or student_name is None:
            continue
        identity = f"{normalize(class_name)}|{normalize(student_name)}"
        hashes.add(hashlib.sha256(identity.encode("utf-8")).hexdigest())

    if not hashes:
        raise SystemExit("No valid class/name rows found.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(sorted(hashes), handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    print(f"Exported {len(hashes)} class/name entries to {args.output}; ID column was ignored.")


if __name__ == "__main__":
    main()
