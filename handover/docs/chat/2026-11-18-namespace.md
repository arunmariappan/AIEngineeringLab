# #team-platform, 18 Nov 2026 (export)

[15:10] sneha: kubectl -n reports says "No resources found"??
[15:11] karthik: the namespace has been rpt-prod since the cluster move on 2 Nov
[15:11] sneha: the reports runbook still says -n reports
[15:12] karthik: yeah. everything is under rpt-prod now: kubectl -n rpt-prod rollout restart deployment/reports-service
