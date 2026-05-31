#!/usr/bin/env python3
"""Download a Google Drive folder to local disk via rclone."""

import sys
import os
import argparse

from utils import REMOTE, parse_folder_id, run_rclone, prompt


def main():
    parser = argparse.ArgumentParser(description="Download Google Drive folder to local disk")
    parser.add_argument("--folder-id", help="Google Drive source folder ID or URL")
    parser.add_argument("--dest", help="Local destination path")
    parser.add_argument("--transfers", type=int, default=4, help="Parallel transfers (default: 4)")
    parser.add_argument("--dry-run", action="store_true", help="Preview without downloading")
    args = parser.parse_args()

    raw_id = (args.folder_id or prompt("Google Drive folder ID or URL")).strip("'\"")
    folder_id = parse_folder_id(raw_id)
    if not folder_id:
        print("Error: no folder ID provided.")
        sys.exit(1)

    dest = (args.dest or prompt("Local destination folder")).strip("'\"")
    if not dest:
        print("Error: no destination provided.")
        sys.exit(1)

    os.makedirs(dest, exist_ok=True)

    print(f"\nSource:      {REMOTE}: (folder {folder_id})")
    print(f"Destination: {dest}")
    print(f"Transfers:   {args.transfers} parallel")
    if args.dry_run:
        print("Mode:        DRY RUN")
    print()

    rc = run_rclone(
        [
            "copy", f"{REMOTE}:.", dest,
            f"--drive-root-folder-id={folder_id}",
            f"--transfers={args.transfers}",
        ],
        dry_run=args.dry_run,
    )

    if rc == 0:
        print("All done.")
    else:
        print(f"Finished with errors (exit {rc})")
        sys.exit(rc)


if __name__ == "__main__":
    main()
