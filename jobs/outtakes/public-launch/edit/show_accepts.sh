#!/bin/bash
# The show gate for the v7 cuts: every remaining smoothness finding is an intended move, named here with its reason.
#   bash edit/show_accepts.sh preview/v07/outtakes-launch-clients-9x16-v6.mp4
set -e
cd "$(dirname "$0")/.."
python3 /home/user/w5-recovery-club-website/.claude/skills/director/scripts/project.py show "$1" --accept \
  "8.433=search bar press: the house 3.5 % press (sin curve, 8 f) starts with speed by design" \
  "8.7=results arrive: three cards rise 4 f apart, each a spring that starts at speed (house rule for UI landings)" \
  "8.733=the search bar's press releases (end of the 8 f press curve) while the cards arrive" \
  "8.8=AJ shotzs' card arrives as an object with start velocity (UI landing spring)" \
  "18.2=booking sheet lands with the 1.5 % UI spring; it covers half the frame, so the tool reads it as camera" \
  "18.233=booking sheet rises in from below with start velocity (UI landing spring)" \
  "20.933=booking sheet feedback after the Book tap: finger lifts, press ring, request shimmer (3.3 px/f)" \
  "23.033=Pay tap feedback (3.5 % press, ring) while SECURE PAYMENTS. rolls in" \
  "23.2=the finger lifts after the Pay tap (2.8 px/f)" \
  "29.433=the delivered photo zooms out into the grid; tiles land with the UI spring (79 % of the frame moves, read as camera)" \
  "29.467=same grid landing: scale settles with the UI spring" \
  "29.6=same grid landing: x settles with the UI spring" \
  "32.633=the grid folds into the wordmark and stops on the beat drop: the hit is the point" \
  "32.867=OUTTAKES lock pops on the beat drop (intended accent)"
