# Plan: v110-release-free-tag

Files:
- skills/workflow-release/scripts/release.py
- skills/workflow-release/scripts/autorelease.py
- dev/toy/test-release-free-tag.sh
Lines: 90
Gates: none
Classes: none

## Claims checked
release.py:340 bump(old_version, args.bump) and :342 exists check; autorelease.py:160 release.bump(cur, part), :163 origin_has_tag; release.origin_has_tag at :33 (refuses on unreadable origin); bump() at :197. All exist.

## Build steps
1. release.py: add `base_version(version, cwd)`: tags from `git tag --list 'v*'` plus `git ls-remote --tags origin` (unreadable origin refuses as origin_has_tag does; no origin = local only); keep tags matching `^v\d+(\.\d+){2,3}$`; return the numeric max of them and `version`. Leave bump() as is.
2. release.py cut: `version = bump(base_version(old_version, cwd), args.bump)`. Keep the exists check as backstop.
3. autorelease.py stage_part: `release.bump(release.base_version(cur, top), ...)`; keep the exists check.
4. Toy dev/toy/test-release-free-tag.sh: throwaway repo + local bare origin; tags up to v1.0.168, VERSION 1.0.112. Row 1 shows the old expression (bump of VERSION) gives 1.0.113 = an existing tag (seen red against old code), the fixed code gives 1.0.169. Row 2: VERSION 1.0.200 newer than all tags gives 1.0.201. Row 3: nothing tagged/pushed outside the temp repo; the real VERSION is unchanged. Register the row in .loop/regression.tsv.
5. Run package, docs and test checks; loosen nothing.

## Could break
Unreadable origin now refuses earlier in cut/autorelease (same wording as today). Mixed 3- and 4-part tags compare numerically, padded with zeros.

## Out of scope
Correcting VERSION on main; tagging, releasing or pushing; major bumps.
