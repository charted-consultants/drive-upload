#!/Users/dakthi/Documents/Factory-Tech/.venv/bin/python3
"""Organise DJI files on SD card into date-based subfolders (2026-05-15)."""

import os
import re
import sys
import shutil

DEFAULT_SOURCE = "/Volumes/SD_Card/DCIM/DJI_001"
DATE_RE = re.compile(r"DJI_(\d{4})(\d{2})(\d{2})\d{6}_")


def prompt(label, default=None):
    hint = f" [{default}]" if default else ""
    val = input(f"{label}{hint}: ").strip()
    return val or default


def main():
    source = prompt("Source folder", default=DEFAULT_SOURCE)
    if not os.path.exists(source):
        print(f"Error: not found: {source}")
        sys.exit(1)

    files = [f for f in os.listdir(source) if os.path.isfile(os.path.join(source, f)) and not f.startswith(".")]

    # Map each file to its date folder
    plan = {}
    skipped = []
    for fname in sorted(files):
        m = DATE_RE.search(fname)
        if not m:
            skipped.append(fname)
            continue
        date_folder = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        plan.setdefault(date_folder, []).append(fname)

    if not plan:
        print("No DJI files found to organise.")
        sys.exit(0)

    # Preview
    print(f"\nWill organise {sum(len(v) for v in plan.values())} files into {len(plan)} date folder(s):\n")
    for date, files_in_date in sorted(plan.items()):
        print(f"  {date}/  ({len(files_in_date)} files)")
    if skipped:
        print(f"\n  Skipping {len(skipped)} file(s) with no date in name:")
        for f in skipped:
            print(f"    {f}")

    confirm = input("\nProceed? [y/N]: ").strip().lower()
    if confirm != "y":
        print("Aborted.")
        sys.exit(0)

    # Move files
    print()
    for date, files_in_date in sorted(plan.items()):
        dest_dir = os.path.join(source, date)
        os.makedirs(dest_dir, exist_ok=True)
        for fname in files_in_date:
            src = os.path.join(source, fname)
            dst = os.path.join(dest_dir, fname)
            shutil.move(src, dst)
            print(f"  {fname} → {date}/")

    print(f"\nDone. {sum(len(v) for v in plan.values())} files organised.")


if __name__ == "__main__":
    main()
