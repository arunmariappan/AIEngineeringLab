# Runbook: month-end checklist
author: Farhan Sheikh · last updated: 2026-06-30 (after PM-2026-06)

Month-end is when shops file GST, so it's our busiest week.

1. **Deploy freeze:** no production deploys on the last two working days of the month or on the first working day of the next month.
2. **GST report job:** it runs on the 3rd of every month at 06:00 IST (moved from the 1st in June, see PM-2026-06). Make sure it has finished before 09:00, when most shops open.
3. **payments-sync:** on the last day of the month, check there's no reconciliation backlog.
4. **Support rota:** two people on chat from 08:00 to 22:00 for the whole week.
