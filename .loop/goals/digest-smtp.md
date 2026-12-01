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
