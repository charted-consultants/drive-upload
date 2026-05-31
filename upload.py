#!/usr/bin/env python3
"""Upload a local folder to Google Drive via rclone, with optional batching."""

import sys
import os
import math
import shutil
import tempfile
import argparse

from utils import REMOTE, parse_folder_id, run_rclone, prompt

BATCH_SIZE = 50


def get_files(source):
    EXCLUDE_EXT = {".lrf"}
    files = []
    for f in sorted(os.listdir(source)):
        if f.startswith("."):
            continue
        if os.path.splitext(f)[1].lower() in EXCLUDE_EXT:
            continue
        full = os.path.join(source, f)
        if os.path.isfile(full):
            files.append(f)
    return files


def run_upload(source, folder_id, transfers, dry_run, batch_label=""):
    return run_rclone(
        [
            "copy", source, f"{REMOTE}:.",
            f"--drive-root-folder-id={folder_id}",
            f"--transfers={transfers}",
            "--exclude=*.LRF",
            "--exclude=*.lrf",
            "--exclude=.*",
            "--exclude=.*/**",
        ],
        dry_run=dry_run,
        label=batch_label,
    )


def main():
    parser = argparse.ArgumentParser(description="Upload folder to Google Drive")
    parser.add_argument("--source", help="Local source folder")
    parser.add_argument("--folder-id", help="Google Drive destination folder ID or URL")
    parser.add_argument("--transfers", type=int, default=4, help="Parallel transfers (default: 4)")
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE,
                        help=f"Files per batch (default: {BATCH_SIZE}, 0 = no batching)")
    parser.add_argument("--dry-run", action="store_true", help="Preview without uploading")
    args = parser.parse_args()

    source = (args.source or prompt("Source folder", default="/Volumes/SD_Card/DCIM/DJI_001")).strip("'\"")
    if not os.path.exists(source):
        print(f"Error: source not found: {source}")
        sys.exit(1)

    raw_id = (args.folder_id or prompt("Google Drive folder ID or URL")).strip("'\"")
    folder_id = parse_folder_id(raw_id)
    if not folder_id:
        print("Error: no folder ID provided.")
        sys.exit(1)

    print(f"\nSource:      {source}")
    print(f"Destination: {REMOTE}: (folder {folder_id})")
    print(f"Transfers:   {args.transfers} parallel")
    if args.dry_run:
        print("Mode:        DRY RUN")

    files = get_files(source)
    batch_size = args.batch_size

    if batch_size == 0 or len(files) <= batch_size:
        print(f"Files:       {len(files)} (no batching)\n")
        rc = run_upload(source, folder_id, args.transfers, args.dry_run)
    else:
        batches = [files[i:i+batch_size] for i in range(0, len(files), batch_size)]
        total_batches = len(batches)
        print(f"Files:       {len(files)} → {total_batches} batches of ~{batch_size}\n")

        tmpdir = tempfile.mkdtemp(prefix="dji_upload_")
        rc = 0
        try:
            for i, batch in enumerate(batches, 1):
                batch_dir = os.path.join(tmpdir, f"batch_{i:03d}")
                os.makedirs(batch_dir)
                for fname in batch:
                    os.symlink(os.path.join(source, fname), os.path.join(batch_dir, fname))

                print(f"Batch {i}/{total_batches} — {len(batch)} files")
                batch_rc = run_upload(batch_dir, folder_id, args.transfers, args.dry_run,
                                      batch_label=f"{i}/{total_batches}")
                if batch_rc != 0:
                    print(f"Batch {i} finished with errors (exit {batch_rc})")
                    rc = batch_rc
                else:
                    print(f"Batch {i} done.")
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    if rc == 0:
        print("\nAll done.")
    else:
        print(f"\nFinished with errors (exit {rc})")
        sys.exit(rc)


if __name__ == "__main__":
    main()
