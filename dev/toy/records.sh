#!/bin/bash
# Shared toy setup for the records gate (DCID-8, REVW-3): a goal cannot pass its plan or review step without a plan or review record committed on
# its branch. A toy that records a plan or review step as done runs `toy_records SLUG STEP` first, from the goal's own directory; it writes the
# record and COMMITS it by path, so the tree stays clean. Any other step does nothing. The gate stays strict; the toy supplies what a worker would.
# usage: . "$here/dev/toy/records.sh"; toy_records SLUG STEP
toy_records() {
  local slug=$1 step=$2 top rel
  case "$step" in plan | review) ;; *) return 0 ;; esac
  top=$(git rev-parse --show-toplevel 2>/dev/null) || return 0
  rel=.loop/goals/$slug.$step.md
  mkdir -p "$top/.loop/goals"
  if [ "$step" = plan ]; then
    printf '# Plan: %s\n\nTest for done line 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12.\n' "$slug" > "$top/$rel"
  else
    printf 'PASS\nThe toy records this review.\n' > "$top/$rel"
  fi
  git -C "$top" add -- "$rel" > /dev/null 2>&1
  git -C "$top" -c user.name=Toy -c user.email=t@example.test commit -q -m "toy $step record for $slug" -- "$rel" > /dev/null 2>&1 || true
}
