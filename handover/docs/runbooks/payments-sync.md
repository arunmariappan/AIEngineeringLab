# Runbook: payments-sync
author: Meera Iyer · last updated: 2026-02-02

## What it does
Every 30 minutes, payments-sync picks up the newest settlement file from PaySetu's SFTP (`/outbound/billbandi/`), copies it into the `bb-settlements-raw` bucket, and reconciles each UPI payment against our invoices.

## When it pages
- **"No settlement file for 2 hours":** PaySetu is late. Check their status page first. If it's on our side, run the job by hand (below).
- **"Recon mismatch":** a shop's payments and invoices disagree. Mismatches up to ₹500 per shop per day are adjusted automatically; above ₹500 the job raises a support ticket.

## Run it by hand
    kubectl -n payments create job --from=cronjob/payments-sync manual-$(date +%s)

## Escalation
If PaySetu is the problem, call their ops line (ask Meera for the number).
