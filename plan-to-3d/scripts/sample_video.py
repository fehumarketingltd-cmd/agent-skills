#!/usr/bin/env python3
"""Extract private overview frames or full-resolution details with local FFmpeg."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("out", type=Path, help="new directory for this clip and pass")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--every", type=float, help="overview interval in seconds (default 2)")
    mode.add_argument("--at", type=float, nargs="+", help="detail times in seconds from start")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="path to a trusted FFmpeg executable")
    args = parser.parse_args()
    exe = shutil.which(args.ffmpeg)
    if not exe or not args.video.is_file():
        parser.error("Provide a local video file and install FFmpeg or set --ffmpeg")
    interval = 2 if args.every is None else args.every
    if not math.isfinite(interval) or interval <= 0 or any(
            t < 0 or not math.isfinite(t) for t in args.at or []):
        parser.error("Use positive intervals and nonnegative finite timestamps")
    if args.out.exists():
        parser.error("Choose a fresh output directory")
    args.out.mkdir(parents=True)
    base = [exe, "-hide_banner", "-nostdin", "-nostats", "-n", "-loglevel", "info",
            "-protocol_whitelist", "file,pipe"]
    frames = []
    for index, timestamp in enumerate(args.at or [None]):
        detail = timestamp is not None
        seek = ["-ss", f"{timestamp:.6f}"] if detail else []
        filters = "showinfo" if detail else (
            f"setpts=PTS-STARTPTS,select='isnan(prev_selected_t)+gte(t-prev_selected_t,{interval:.9f})',"
            "scale='min(1280,iw)':-2:flags=lanczos,showinfo")
        filename = f"detail-{index+1:04d}.png" if detail else "view-%06d.jpg"
        opts = ["-frames:v", "1", "-update", "1"] if detail else ["-fps_mode", "vfr", "-q:v", "2"]
        cmd = base + seek + ["-i", str(args.video.resolve()), "-map", "0:V:0", "-map_metadata", "-1",
                            "-an", "-sn", "-dn", "-vf", filters] + opts + [filename]
        run = subprocess.run(cmd, cwd=args.out, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL,
                             encoding="utf-8", errors="replace")
        times = re.findall(r"\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:\s*([-+\d.eE]+)", run.stderr)
        files = [args.out / filename] if detail else sorted(args.out.glob("view-*.jpg"))
        if run.returncode or not times or not files or not files[0].is_file() or (
                not detail and len(files) != len(times)):
            parser.error(f"Cannot extract frames (requested time {timestamp}). "
                         "Check format, FFmpeg and duration. Partial output is unverified.")
        for path, pts in zip(files, times):
            record = {"file": path.name}
            if detail:
                record["requested_s"] = timestamp
            else:
                record["time_s"] = float(pts)
            frames.append(record)
    (args.out / "frames.json").write_text(json.dumps(frames, indent=2), encoding="utf-8")
    print(f"Extracted {len(frames)} frames. Keep frames and frames.json private.")


if __name__ == "__main__":
    main()
