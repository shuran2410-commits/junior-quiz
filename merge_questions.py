#!/usr/bin/env python3
"""Merge topic JSON files from ../tiku into all_questions.json."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def category_from_filename(filename: str) -> str:
    stem = Path(filename).stem
    return re.sub(r"^题库导出_\d+题_", "", stem)


def main() -> None:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Merge topic question banks.")
    parser.add_argument("--input-dir", type=Path, default=here.parent / "tiku")
    parser.add_argument("--output", type=Path, default=here / "all_questions.json")
    args = parser.parse_args()

    files = sorted(args.input_dir.glob("*.json"))
    if not files:
        raise SystemExit(f"No JSON question files found in: {args.input_dir}")

    merged: list[dict] = []
    for source in files:
        with source.open("r", encoding="utf-8-sig") as handle:
            questions = json.load(handle)
        if not isinstance(questions, list):
            raise ValueError(f"{source.name} must contain a JSON array")
        category = category_from_filename(source.name)
        for index, question in enumerate(questions, start=1):
            if not isinstance(question, dict):
                raise ValueError(f"{source.name}: question {index} is not an object")
            merged.append({
                **question,
                "id": f"{source.stem}:{index}",
                "category": category,
                "source": source.name,
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(merged, handle, ensure_ascii=False, indent=2)
        handle.write("\n")

    print(f"Merged {len(merged)} questions from {len(files)} files into {args.output}")
    for source in files:
        print(f"  {category_from_filename(source.name)}")


if __name__ == "__main__":
    main()
