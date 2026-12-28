#!/bin/sh
exec 2>>"$HOME/mclos.log"
if [ -n "$WINDOWID" ]; then
  xprop -id "$WINDOWID" -f _MOTIF_WM_HINTS 32c -set _MOTIF_WM_HINTS '2, 0, 0, 0, 0'
  xdotool windowmove "$WINDOWID" 0 0 windowsize "$WINDOWID" 480 270
fi
exec python3 -B launcher.py
