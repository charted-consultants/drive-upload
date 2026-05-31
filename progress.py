#!/usr/bin/env python3
"""Check progress / list files in a Google Drive folder via rclone."""

import subprocess
import sys
import argparse

from utils import REMOTE, parse_folder_id


def main():
    parser = argparse.ArgumentParser(description="Check Google Drive folder contents")
    parser.add_argument("--folder-id", help="Google Drive folder ID or URL to inspect")
    parser.add_argument("--list", action="store_true", help="List files (default: show folder sizes)")
    args = parser.parse_args()

    if args.folder_id:
        folder_id = parse_folder_id(args.folder_id)
    else:
        print("Paste the Google Drive folder ID or URL to inspect:")
        folder_id = parse_folder_id(input("> "))

    if not folder_id:
        print("Error: no folder ID provided.")
        sys.exit(1)

    remote_path = f"{REMOTE}:."
    print(f"\nChecking folder: {folder_id}\n")

    cmd = (
        ["rclone", "ls", remote_path, f"--drive-root-folder-id={folder_id}"]
        if args.list
        else ["rclone", "size", remote_path, f"--drive-root-folder-id={folder_id}"]
    )

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"\nFailed (exit {e.returncode})")
        sys.exit(e.returncode)
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(1)


if __name__ == "__main__":
    main()
