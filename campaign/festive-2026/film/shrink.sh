#!/bin/bash
# shrink.sh <masterDir> <film.mp4 ...>   keeps the master, writes a phone-friendly file in its place
m=$1; shift; for f in "$@"; do cp "$f" "$m/" && ffmpeg -v error -y -i "$m/$(basename "$f")" -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart "$f"; done
