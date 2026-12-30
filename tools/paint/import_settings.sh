#!/bin/sh
# Store the painted art lossy, which keeps the web download small. Run from the repo root.
timeout 300 ${GODOT:-godot} --headless --import . >/dev/null 2>&1
for f in art/grove/*.import art/covers/*.webp.import art/cast/pod*.import art/cast/moth*.import; do
	sed -i 's#^compress/mode=.*#compress/mode=1#; s#^compress/lossy_quality=.*#compress/lossy_quality=0.9#' "$f"
done
timeout 300 ${GODOT:-godot} --headless --import . 2>&1 | grep -i error
