# Post-mortem PM-2026-09: late PaySetu settlements
date: 2026-09-21 · author: Meera Iyer · severity: P1

**What happened:** three times in September, PaySetu's settlement file arrived 2 to 3 hours late. Shops saw payments as missing and called support. On 19 Sept nobody acknowledged the page for 40 minutes.

**Decisions:**
1. payments-sync runs every 20 minutes instead of every 30.
2. P1 escalation: if a page isn't acknowledged within 15 minutes (it used to be 30), escalate to Farhan Sheikh.
3. Meera shares PaySetu's ops escalation contact with the team.

**Status:** 1 and 2 done on 24 Sept. 3 is still open.
