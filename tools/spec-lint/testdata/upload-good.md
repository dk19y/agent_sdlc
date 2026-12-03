# Upload files

## Goal

Let a signed-in User upload a file to the Web App and see when processing is done. Large files are rejected early so storage stays predictable.

## Glossary

**Web App** (actor) — the browser client together with its HTTP API.
**User** (actor) — a person with an account.
**Upload** (entity) — a file a User submits for processing. Has size (File Size), owner (User) and status (Upload Status).
**Upload Status** (enum) — pending, processing, done, failed.
**File Size** (value) — non-negative integer, bytes. Upper limit 10 MB.
**Upload Submitted** (event) — a User sends an Upload to the Web App.
**Storage Unreachable** (event, failure) — the Web App cannot reach object storage.
**Offline Mode** (feature) — build variant that queues Uploads locally until the network returns.

## Requirements

REQ-1: When a User submits an Upload, the Web App shall set the Upload's status to pending.
REQ-2: If the Upload's size exceeds 10 MB, then the Web App shall reject the Upload with status 413.
REQ-3: While the Upload is processing, the Web App shall show a progress indicator on the Upload.
REQ-4: If Storage Unreachable occurs, then the Web App shall set the Upload's status to failed.
REQ-5: Where Offline Mode is enabled, when a User submits an Upload, the Web App shall queue the Upload locally.
REQ-6: Upload latency: p95 time from Upload Submitted to status done is at most 30 s for a 10 MB file, measured in the staging load test.

## Non-goals

Resumable uploads. Virus scanning. Sharing an Upload with another User.

## Acceptance

- REQ-1: `go test ./upload -run TestSubmitSetsPending`
- REQ-2: `go test ./upload -run TestRejectsOversize`
- REQ-3: Playwright `upload-progress.spec.ts`
- REQ-4: `go test ./upload -run TestStorageDown`
- REQ-5: `go test ./upload -tags offline -run TestQueuesLocally`
- REQ-6: k6 script `load/upload.js` in staging

## Boundaries

- Always: run `go test ./...` before proposing a change.
- Ask first: adding a dependency or changing the storage schema.
- Never: commit credentials or edit files under `vendor/`.
