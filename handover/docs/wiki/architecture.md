# Wiki: architecture overview
author: Meera Iyer · last updated: 2026-05-08

- Everything runs on AWS in Mumbai (ap-south-1), in the production account. One Kubernetes cluster per environment.
- **Services:** invoice-api (the main API the app talks to), reports-service, payments-sync, notifier (WhatsApp and SMS), bridge-gateway (the cloud side of pos-bridge), and pos-bridge itself, which runs in the shop, not in the cloud.
- **Databases:** PostgreSQL for invoices and reports (reports-db, with read replicas for exports), and Redis for sessions.
- **Feature flags:** flagpole, our own small tool.
- **Logs and dashboards:** Grafana.
