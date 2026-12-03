# Runbook: reports-service
author: Meera Iyer · last updated: 2026-03-14

## Restart
    kubectl -n reports rollout restart deployment/reports-service

## Health check
    curl -s https://reports.internal.billbandi.example/healthz
Inside the cluster the service listens on port 8443.

## Slow exports
Exports read from `reports-db-replica-1`, never from the primary. If exports are slow, check replica lag on the database dashboard in Grafana. Above 60 seconds of lag, pause scheduled exports until it catches up.
