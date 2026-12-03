Rule EARS-20 — the When-trigger is an event, not a state.

In EARS, "When <trigger>" names something that happens at a moment in time. Something that stays true over a period is a state and belongs in a "While <state>" clause instead.

Question: Is the target a moment-in-time event?

Pass:
- "the User submits the form" (an action that happens once)
- "an Upload Submitted event is received"
- "the timer expires"
- "the battery level drops below 10 %" (the crossing is a moment)

Fail:
- "the User is logged in" (lasting state → While the User is logged in)
- "the Upload is processing" (lasting state → While)
- "the network is unavailable" (lasting condition → While, or If…then if abnormal)
- "the cart contains items" (lasting state)
