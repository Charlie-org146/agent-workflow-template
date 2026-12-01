# the template's mail goes through SMTP (Gmail) instead of Cloudflare

- Slug: digest-smtp
- Review: one
- Touches: .loop/config.json
- ETA: 265 active minutes (estimate 212m plus a 25% margin)

## Done lines

Frozen. A wrong done line needs a new goal.

1. .loop/config.json's digest_mail is "smtp", and nothing else in the config changes; the settings page and table rows that show it regenerate with the tool.
2. The toy for the mail route shows smtp selected, red first on today's value.
3. The package and suite line.

## Verify by hand

<!-- Numbered steps for a person, each with an Expect: line. A release needs this. -->

## Notes for review

Owner C901 (item 284 step 3): "use smtp for the email". smtp_host smtp.gmail.com and smtp_port 465 are already set on main. Senders that read digest_mail: notify.py, page.py and hourly.py (all through mailbox and workflow-health mail.py, with the machine's mail.env), and the health digest round (mail.py). No GitHub workflow in this repo sends mail, so no GitHub secret is needed here. No test mail until the owner types "send the test mail".

## PR notes

- The committed change is one config line. Proof, from `git diff origin/main..HEAD -- .loop/config.json` (origin/main 4d0f6d310):

```
@@ -55,7 +55,7 @@
   "govern_hook": true,
-  "digest_mail": "cloudflare",
+  "digest_mail": "smtp",
   "test_budget_minutes": 15,
```

  `git diff origin/main..HEAD --numstat -- .loop/config.json` prints `1  1`, and `auto_approve` is `true` on origin/main and `true` at HEAD (the local-only `false` was never committed; this worktree keeps it with skip-worktree).
- `.loop/START.md`'s Settings row for digest_mail was regenerated with `entry.py write` (now `smtp`). `settings.py reference --write` could not run (its references folder is missing on main, not this goal's); the Setup wiki page shows the built-in default, which stays `cloudflare`.
- The toy `dev/toy/test-digest-smtp.py` shows `digest_mail` is smtp and `mail.settings` selects smtp with smtp.gmail.com on 465; it reads no mail.env or secret and sends nothing. It was red first against a copy of the committed config that still said cloudflare, and the regression row `digest-smtp-route` was seen red through `regression.py red` with a break that sets cloudflare.
- No mail is sent, and none until the owner types "send the test mail". The owner must also confirm that the machine's mail.env holds the SMTP pair (`DIGEST_SMTP_USER`, `DIGEST_SMTP_PASSWORD`): without it the page, hourly and notify senders stop quietly with "not set up" (status 0). This goal never reads or writes mail.env.
- Named follow-ups from the plan readers (not protected-class, not fixed here): `review.py` sends composed release text without the private-name scan on either route (not touched by this change); an smtp attempt can run longer than a cloudflare one (30 s per socket step) though every caller kills it at its own limit; the Settings row's explanation still says "keys live only in Actions secrets"; the toy reads the working-tree config, so a local config that differs turns it red.
