#!/usr/bin/env python3
"""Shared helpers for rclone-based Drive tools."""

import json
import subprocess

REMOTE = "charted"


def parse_folder_id(raw):
    if "folders/" in raw:
        return raw.split("folders/")[-1].split("?")[0].strip()
    return raw.strip()


def format_size(bytes_val):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} PB"


def format_speed(bps):
    return format_size(bps) + "/s"


def format_eta(seconds):
    if seconds is None or seconds <= 0:
        return "--"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}h {m}m"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"


def monitor_stats(proc, label=""):
    for line in proc.stderr:
        line = line.strip()
        if not line:
            continue
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue

        if entry.get("level") == "error":
            msg = entry.get("msg", "")
            if msg:
                print(f"\n  ERROR: {msg}")
            continue

        stats = entry.get("stats")
        if not stats:
            continue

        transferred = stats.get("bytes", 0)
        total = stats.get("totalBytes", 0)
        speed = stats.get("speed", 0)
        eta = stats.get("eta", 0)
        files_done = stats.get("transfers", 0)
        files_total = stats.get("totalTransfers", 0)
        errors = stats.get("errors", 0)
        pct = (transferred / total * 100) if total > 0 else 0

        bar_width = 30
        filled = int(bar_width * pct / 100)
        bar = "█" * filled + "░" * (bar_width - filled)

        prefix = f"[{label}] " if label else ""
        parts = [
            f"{prefix}[{bar}] {pct:.1f}%",
            f"{format_size(transferred)} / {format_size(total)}",
            format_speed(speed),
            f"ETA {format_eta(eta)}",
            f"Files: {files_done}/{files_total}",
        ]
        if errors:
            parts.append(f"⚠ {errors} error(s)")

        print("\r" + "  ".join(parts), end="", flush=True)

    print()


def run_rclone(args, *, dry_run=False, label=""):
    """Run rclone with JSON logging and stream progress. Returns exit code."""
    cmd = [
        "rclone", *args,
        "--use-json-log",
        "--stats=2s",
        "--stats-log-level=NOTICE",
        "--retries=10",
        "--retries-sleep=10s",
        "--low-level-retries=10",
    ]
    if dry_run:
        cmd.append("--dry-run")

    proc = subprocess.Popen(cmd, stderr=subprocess.PIPE, text=True)
    monitor_stats(proc, label=label)
    proc.wait()
    return proc.returncode


def prompt(label, default=None):
    hint = f" [{default}]" if default else ""
    val = input(f"{label}{hint}: ").strip()
    return val or default
