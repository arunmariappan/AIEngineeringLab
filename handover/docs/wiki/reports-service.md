# Wiki: reports-service
author: Meera Iyer · last updated: 2026-04-22

reports-service builds the monthly GST reports and every export on the reports page.

- Formats: CSV, Excel (XLSX) and PDF. Kannada PDFs need the Noto Sans Kannada font in the container image.
- One export file holds at most 48,000 rows. Bigger exports are split into parts (part-1, part-2, …) and zipped.
- The monthly GST report job runs on the 1st of every month at 02:00.
- Paid plans also get scheduled exports by email.
