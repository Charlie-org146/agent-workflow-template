# Design: v110-release-free-tag (#5883)

## Problem
`release.py cut` (release.py:340) and `autorelease.py` stage_part (autorelease.py:160) bump from the `VERSION` file only. When `VERSION` (1.0.112) is behind the newest tag (v1.0.168), the bump gives an existing tag and the cut refuses at the exists check (release.py:342; autorelease.py:167).

## Approaches
1. Base the bump on the newest of `VERSION` and every tag (local + origin), in one shared helper in release.py that both callers use. Cost: a tag listing (`git tag --list`, plus one `ls-remote --tags origin`). Risk: origin unreadable; keep the existing rule that an unreadable origin refuses, never reads as "no tags".
2. Loop the bump while the tag exists. Cost: one ls-remote per try. Risk: walks one tag at a time from 1.0.112 (56 tries), still wrong when the next free tag skips a newer series; does not answer "after the newest".

## Chosen: 1
Add `release.base_version(version, cwd)`: parse tags matching `v` + the VERSION shape (X.Y.Z or W.X.Y.Z), take the numeric max of those and `version`, return it. `bump()` is untouched. `cut` and `autorelease.stage_part` call `bump(base_version(...), part)`. The exists check stays as a backstop. Nothing writes VERSION, tags or pushes beyond today's release path; correcting VERSION on main stays a release step.

## Done lines
1. tags up to v1.0.168, VERSION 1.0.112: base = 1.0.168, patch gives 1.0.169.
2. VERSION newer than every tag: base = VERSION, behaviour unchanged.
3. Toy dev/toy/test-release-free-tag.sh: temp repo with tags and a VERSION; the old bump logic (git stash of the fix, or the old expression) is seen picking an existing tag, the fixed code a free one.
4. The toy uses a throwaway repo with a local bare origin; it creates no tag outside it, releases and pushes nothing, and leaves the repo's VERSION as is.
5. Existing package, docs and test checks pass; no test is loosened.

## Open questions
None for the owner. (Non-matching tags such as v1.0.1-rc are ignored.)
