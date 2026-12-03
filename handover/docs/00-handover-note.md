# Handover note: Meera Iyer
date: 2026-11-20 · to: whoever picks up platform on-call · last day: 2026-11-27

Hi! Sorry this is short. Three services, roughly in order of how often they page:

**payments-sync** pulls PaySetu's settlement files and reconciles them against our invoices. Owner from 27 Nov: **Sneha Kulkarni** (she's done most of the recon work anyway). The runbook is mostly right except the schedule; check the September post-mortem.

**reports-service** builds the GST reports and every export on the reports page. Owner: you, with Karthik Gowda as backup. The Export 500s from this month are written up in the November post-mortem. Something about the database replica changed in October; it's in the meeting notes, and I never updated the runbook.

**pos-bridge** is the small box in the shop that talks to the receipt printer and the barcode scanner. Farhan owns it until we hire someone. Rollouts follow the canary runbook.

Things I meant to write down and didn't:
- PaySetu's ops escalation line. It's saved in my phone; I'll add it here before I go.
- Which runbooks are stale. At least two are.
- The month-end checklist is in runbooks/. Read it before the end of November.

I'm on #team-platform for two more weeks if you're stuck. Good luck. The shop owners are lovely.
