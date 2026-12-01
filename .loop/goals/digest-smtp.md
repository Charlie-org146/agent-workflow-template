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
