"""Reconcile repository records with the published 2015–2026 cohort counts."""

import argparse
import csv
from collections import Counter
from pathlib import Path


YEARS = range(2015, 2027)
NAMED = ("Java", "TypeScript", "Python", "JavaScript", "Go", "C#")
GROUPS = NAMED + ("Other",)
FIELDS = ("repository_id", "full_name", "created_year", "primary_language")
COHORT_FIELDS = ("year", "collected", "classified", "microservices") + GROUPS
COHORTS = Path(__file__).resolve().parents[1] / "data" / "cohorts.csv"


def _rows(path, fields):
    """Read records without including their contents in error messages."""
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            if next(reader, None) != list(fields):
                raise ValueError(f"Expected CSV header {','.join(fields)}")
            for row in reader:
                if len(row) != len(fields):
                    raise ValueError(f"Line {reader.line_num} needs {len(fields)} fields")
                yield reader.line_num, row
        except (csv.Error, UnicodeError) as exc:
            raise ValueError(f"Invalid UTF-8 CSV near line {reader.line_num}") from exc


def _number(value, line):
    if not value.isascii() or not value.isdecimal() or len(value) > 20:
        raise ValueError(f"Invalid integer on line {line}")
    return int(value)


def aggregate(path):
    """Return counts by year and group, plus totals for the original labels."""
    by_year = {year: Counter() for year in YEARS}
    labels = Counter()
    seen = set()
    for line, (key, name, year, language) in _rows(path, FIELDS):
        key, year = _number(key, line), _number(year, line)
        if key == 0 or key in seen:
            raise ValueError(f"Zero or duplicate repository ID on line {line}")
        seen.add(key)
        if year not in by_year:
            raise ValueError(f"Creation year outside the study period on line {line}")
        if name.count("/") != 1 or not all(name.split("/")) or any(c.isspace() for c in name):
            raise ValueError(f"Expected owner/repository on line {line}")
        if language.strip() != language:
            raise ValueError(f"Unexpected whitespace in primary_language on line {line}")
        labels[language] += 1
        by_year[year][language if language in NAMED else "Other"] += 1
    return by_year, labels


def verify(path, cohorts_path=COHORTS):
    """Return the reconciled year counts, raising ValueError for discrepancies."""
    by_year, labels = aggregate(path)
    seen = set()
    errors = []
    for line, row in _rows(cohorts_path, COHORT_FIELDS):
        year, collected, classified, total, *counts = [_number(v, line) for v in row]
        if year not in by_year or year in seen:
            raise ValueError(f"Unexpected or duplicate year on cohort line {line}")
        seen.add(year)
        if not collected >= classified >= total == sum(counts):
            raise ValueError(f"Inconsistent reference counts for {year}")
        for group, expected in zip(GROUPS, counts):
            actual = by_year[year][group]
            if actual != expected:
                errors.append(f"{year} {group} expected {expected}, found {actual}")
    if seen != set(YEARS):
        raise ValueError("The reference must contain every year from 2015 through 2026")
    # Cross-check labels that share the same slice in the charts.
    for label, expected in {"Rust": 42, "HTML": 24, "Jupyter Notebook": 24,
                            "Kotlin": 23, "": 13}.items():
        if labels[label] != expected:
            errors.append(f"{label or 'Missing language'} expected {expected}, found {labels[label]}")
    if sum(labels.values()) != 2272:
        errors.append(f"Expected 2,272 repositories, found {sum(labels.values()):,}")
    if errors:
        raise ValueError("\n".join(errors))
    return by_year


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repositories", type=Path, help="CSV with one row per repository")
    parser.add_argument("--cohorts", type=Path, default=COHORTS, help="Reference cohort CSV")
    args = parser.parse_args()
    try:
        verify(args.repositories, args.cohorts)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print("Verified 2,272 unique repositories across 12 creation years and seven language groups.")


if __name__ == "__main__":
    main()
