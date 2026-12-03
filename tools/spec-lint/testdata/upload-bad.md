# Upload files (bad on purpose)

## Goal

Uploads.

## Glossary

**Web App** (actor) — the browser client together with its HTTP API.
**User** (person) — a person with an account.
**Upload** (entity) — an Upload a User submits. Has size (Size), status (Upload Status).
**Upload Status** (enum) — pending.
**Notifier** (actor) — sends emails.
**Uploader** (entity) — Aliases: User.

## Requirements

REQ-1: When the User is logged in, the dashboard shall load quickly and show notifications.
REQ-2: If the Upload is too large the Web App shall reject it.
REQ-3: When a User submits an Upload, if storage is down, then the Web App shall retry.
REQ-4: When a User submits an Upload or drops a file, the Web App shall be notified.
REQ-5: The Web App shall respond within 2 and/or retry TBD.
REQ-6: While the Upload is uploading, the Web App shall show a spinner.
REQ-7: Where the User is offline, the Web App shall queue the Upload.
REQ-8: The Web App shall not lose data.
REQ-8: Duplicate id.
REQ-9a: Malformed id.
REQ-10: The Web App must keep uploads safe.
REQ-11: When the timer expires, while the Upload is processing, the Web App shall cancel the Upload.

## Acceptance

- REQ-1: manual check
- REQ-42: does not exist

## Boundaries

- Always: run the tests.
