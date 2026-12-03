# Post-mortem PM-2026-06: late GST reports
date: 2026-06-04 · author: Farhan Sheikh · severity: P1

**What happened:** the monthly GST report job ran on the 1st at 02:00, before PaySetu's last settlement file for May had arrived. Reports for many shops were missing their last day of payments, and shop owners filed the wrong totals.

**Decision:** the job now runs on the 3rd of every month at 06:00 IST, after the last settlement file is in.

**Actions:** update the month-end checklist (done 30 Jun). Update the reports-service wiki page (not done).
