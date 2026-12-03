# #team-platform, 14 Jul 2026 (export)

[10:12] divya: Arogya Pharmacy says their stock sync keeps failing with 429 errors
[10:14] karthik: their integration is hammering us. the limit is 120 requests a minute per shop key
[10:15] karthik: they send all their stores through ONE key, so they hit it in seconds
[10:16] divya: what do I tell them?
[10:17] karthik: one key per shop. I'll put that in the comments in rate-limits.yaml
[10:18] divya: thanks
