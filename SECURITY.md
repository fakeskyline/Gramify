# Security policy

## Supported versions

Security fixes are made against the latest published Gramify release. If you
use an older version, upgrade to the latest release before reporting an issue.

## Reporting a vulnerability

Please do not publish exploitable details in a public issue.

Use GitHub's **Report a vulnerability** action on the repository's Security
tab to send a private vulnerability report. Include:

- affected Gramify version and Python version;
- a concise impact description;
- minimal reproduction steps or a proof of concept that does not expose real
  credentials or other users' data;
- any suggested mitigation, if known.

If private vulnerability reporting is unavailable, contact the maintainer
through the contact method listed in the GitHub profile and request a private
security-reporting channel. Do not include bot tokens, passwords, or personal
data in the initial message.

## Response

The maintainer will acknowledge a report when reasonably possible, assess
severity and affected versions, and coordinate a fix and disclosure timeline
with the reporter. Please allow time for a fix before public disclosure.

## Secret handling

- Store bot tokens in environment variables or a secret manager.
- Never commit tokens, session strings, or production database files.
- Rotate a token immediately if it may have been exposed.
- Redact credentials from logs and bug reports.
