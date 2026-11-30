# Choosing BARBIE's brain

The five questions are in `scripts/compare_models.py`. To fill this file with real results, run each of two free models, then build the report:

```bash
FRIDAY_MODEL=llama3.2 python scripts/compare_models.py
FRIDAY_MODEL=qwen2.5  python scripts/compare_models.py
python scripts/compare_models.py --report llama3.2 qwen2.5
```

Not run yet: no model was reachable when this was written, so there are no results or choice to report.
