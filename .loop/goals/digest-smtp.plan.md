# Plan: digest-smtp, the template's mail goes through SMTP (Gmail)

Files: .loop/config.json, .loop/START.md, .loop/regression.tsv, .loop/regression-relevel.tsv, dev/toy/test-digest-smtp.py
Lines: 45
Gates: package suite, private-name scan, the mail route toy
Classes: none

## Change

1. .loop/config.json: `digest_mail` from "cloudflare" to "smtp"; nothing else. The file is skip-worktree here with a local-only `auto_approve false` (R18), so the commit is made on top of the COMMITTED file and the committed diff is exactly the one line; the local value and skip-worktree are restored after.
2. The tool's regeneration: `entry.py write` (workflow-docs) rewrites the Settings table row in .loop/START.md. `settings.py reference --write` cannot run (the references folder is missing on main; not this goal's); the wiki's Setup page shows each setting's built-in default, which stays cloudflare, so it does not change.
3. A toy, dev/toy/test-digest-smtp.py: loads workflow-health mail.py (the route notify.py, page.py and hourly.py all use) and the config, and shows `digest_mail` is smtp and `mail.settings` selects smtp with smtp.gmail.com on 465. It reads no mail.env and no secret and sends nothing. Seen red first against a copy of the committed config that still says cloudflare, then green. A regression row (`digest-smtp-route`) runs it and is seen red through `regression.py red` with a break that sets cloudflare.
4. No mail is sent, and none until the owner types "send the test mail".

## Build rules

- BR-ONE-LINE: the committed diff of .loop/config.json is exactly the digest_mail line (checked with `git show --stat` and `git show`).
- BR-NO-SECRETS: the toy and the change open no mail.env or secrets file and send nothing.
- BR-LOCAL-KEPT: the local auto_approve false and skip-worktree on .loop/config.json are restored after the commit and never committed.

Protected classes: none are touched (the recipient and the private-name scan are not changed; the route's host stays smtp.gmail.com, which mail.py's own check allows).
