# Runbook: the Export button returns 500
author: Karthik Gowda · last updated: 2026-11-12

Symptom: shops on paid plans get a 500 when they export a PDF from the reports page.

1. Turn `export_v2` off for paid plans in flagpole:

       flagpole set export_v2 --plan paid --off

2. Check that the reports-service image still has the Kannada font installed (see PM-2026-11).
3. Tell support to suggest CSV export meanwhile: CSV doesn't need fonts.
