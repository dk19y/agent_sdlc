Rule EARS-24 — the response is externally observable and testable.

The target is the text after "shall". A tester must be able to write a concrete pass/fail check for it by observing the system from outside: an output, a stored record, a message sent, a status code, a UI change, a state transition that can be queried.

Question: Could a test observe whether the system did exactly this?

Pass:
- "return status 413" 
- "display an error banner with the text \"File too large\""
- "set the Upload's status to failed"
- "send an Upload Completed event to the Notifier"
- "render the dashboard within 1 s"

Fail:
- "handle the error gracefully" (no observable outcome)
- "be secure" (a quality, not a behaviour)
- "ensure a good user experience"
- "try to process the Upload" (no definite outcome)
- "support uploads" (capability, not a behaviour — what does it do?)
