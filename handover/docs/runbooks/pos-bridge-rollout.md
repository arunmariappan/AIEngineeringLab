# Runbook: pos-bridge rollout
author: Farhan Sheikh · last updated: 2026-08-19

New pos-bridge versions go out in two waves:

1. **Canary, Tuesday 23:00:** the Mysuru shops, about 300 of them. Priya on the Mysuru shop-success team warns them that morning.
2. **Everyone else, Thursday 23:00,** but only if the canary produced no new tickets.

Rollback:

    bandictl rollout undo pos-bridge --wave canary

Never start a rollout in the last week of the month.
