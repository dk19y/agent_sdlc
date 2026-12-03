# How to waive a rule for 90 days

Waivers suspend one rule for one app for at most 90 days. Only rules with `exception_policy: allowlist` can be waived.

## Steps

1. **Confirm the rule is waivable.** In `rules/<DIMENSION>.yaml`, find the rule and check its `exception_policy`. If it is `none`, stop — the rule cannot be waived, and a waiver cannot make it so.

2. **Open the app's `quality-exceptions.yaml`.** This file lives next to the app's `catalog-info.yaml`. Create it if it does not exist.

3. **Add a waiver record:**

   ```yaml
   - id: W-2026-017
     rule_id: QUALITY_SIZE_002
     reason: Generated parser exceeds the function length limit; replacement planned in Q1.
     requested_by: orders-team
     approved_by: quality-owners
     approved_on: 2026-11-23
     expires: 2027-02-21
     issue: "#514"
   ```

   The `id` is unique within the app. `approved_by` must be the owner of the rule's dimension — a team cannot approve its own waiver. `expires` is at most 90 days after `approved_on`. `issue` links to the tracked work that will remove the need for the waiver; waivers are tech debt and have to point at something being done about it.

4. **Open a PR with the waiver.** The reviewer is the dimension owner.

5. **Rerun the check:**

   ```sh
   python3 tools/check.py <app>
   ```

   The finding for the waived rule now reads `exempt` with a `waiver_id`. It no longer counts toward the verdict, but it is listed in the report under *Waivers*.

## When to use a waiver, and when not to

Use a waiver when the rule is right but the fix is genuinely scheduled. Do not use a waiver to disagree with the rule — if the rule is wrong, [propose an amendment](./amend-a-rule.md) instead.

Do not use a waiver as a quiet retirement. The 90-day expiry exists so that the rule returns and the problem becomes visible again. A waiver that keeps getting renewed with no issue progress is a sign the rule or the plan is broken; raise it in review.

## Related

- Tutorial: [Attest a practice](../tutorials/attest-a-practice.md)
- Explanation: [Why waivers expire](../explanation/why-waivers-expire.md)
- Reference: [Waiver record](../reference/waiver-record.md)
