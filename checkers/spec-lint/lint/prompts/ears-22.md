Rule EARS-22 — the keyword matches whether the situation is normal or abnormal.

In EARS, "When" introduces a normal, expected event in the system's intended operation. "If … then" introduces an unwanted situation: a fault, error, failure, timeout, invalid input or misuse.

The target is written as "When: <trigger>" or "If: <condition>".

Question: Does the keyword fit? Pass when a When-target is normal OR an If-target is abnormal. Fail when a When-target describes a failure/error/invalid situation, or an If-target describes normal intended operation.

Pass:
- "When: the User submits the form"
- "When: the payment succeeds"
- "If: the connection to storage is lost"
- "If: the uploaded file exceeds the size limit"
- "If: the token has expired"

Fail:
- "When: the payment fails" (abnormal → If the payment fails, then …)
- "When: the User enters an invalid email" (invalid input → If … then)
- "If: the User selects dark mode" (normal choice → When the User selects dark mode, …)
- "If: the User clicks Save" (normal action → When)
