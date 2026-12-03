# Post-mortem PM-2026-04: garbled Kannada receipts
date: 2026-04-18 · author: Divya Nair · severity: P2

**What happened:** after we added Kannada receipts, shops with Kaagaz K80 printers saw little boxes instead of Kannada letters.

**Root cause:** Kaagaz K80 firmware before version 2.4 has no Kannada character set.

**Fix:** firmware 2.4, pushed through the printer settings in the app. Kaagaz K58 printers weren't affected.

**Actions:** a support runbook for the fix (done in September).
