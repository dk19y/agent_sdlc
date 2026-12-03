# Upload files (bad on purpose)

## Goal

Let a [[User]] upload a file.

## Requirements

REQ-1: When a [[User]] submits an [[Upload]], the [[Web App]] shall add the [[Upload]] to the [[Queue]].
REQ-2: If the [[Upload|document]]'s size exceeds 10 MB, then the [[Web App]] shall reject the [[Upload]] with status 413.

## Non-goals

Resumable uploads.

## Acceptance

- REQ-1: `go test ./upload -run TestQueues`
- REQ-2: `go test ./upload -run TestRejectsOversize`

## Boundaries

- Always: run the tests.
- Ask first: adding a dependency.
- Never: commit credentials.
