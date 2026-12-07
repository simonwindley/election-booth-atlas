#!/bin/zsh
# Double-click to keep this Mac fully awake, screen included, until you close this window or press Ctrl+C.
# Use it for overnight browser trawls: browser automation can stall once the screen sleeps or locks.
# Keep the Mac plugged in and the lid open (closing the lid sleeps it regardless).
echo "Keeping the Mac and its screen awake. Close this window (or Ctrl+C) to let it sleep again."
caffeinate -dims
