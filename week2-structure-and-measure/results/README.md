# results/

Your runs are saved here for you, and you commit them: they're part of your hand-in.

| File | Written by | What it is |
|---|---|---|
| `bridge1_report.json` | `uv run bridge1_python.py` | Bridge 1's score |
| `triage_v1_….json`, `triage_v2_….json` | `uv run lab2_triage_eval.py` | Lab 2's mark sheets, one per prompt version and model |
| `handover_v1_….json`, `handover_v2_….json` | `uv run lab3_handover_baseline.py` | Lab 3's score cards |
| `baseline.json` | Lab 3, with `SAVE_AS_BASELINE = True` | your baseline: the number Week 3 has to beat |

A new run with the same prompt version and model replaces the old file. Nothing secret ever goes in this folder: your key stays in `.env`, which git ignores.
