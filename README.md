# Shipzu Lite Full-Stack Challenge

This project contains a small data-processing script and a minimal static UI to preview KPIs computed from the sample dataset.

## How to run

Prerequisites: Python 3.8+.

### 1) Regenerate `submission.json`

From the folder containing `compute_kpis.py` run:

```bash
python3 compute_kpis.py
```

What the script does:

- The script looks for a file matching `shipzu_sample_orders_IST*.csv` in the script folder and parent folders.
- When it finds the CSV it computes the KPIs and writes the JSON to:

```
Shipzu_Lite_Minimal_UI_Template(1)/submission.json
```

### 2) Serve the UI (required for fetch())

Serve the `ui` folder over HTTP and open the page in your browser:

```bash
cd ../Shipzu-Challenge-Submission/ui
python3 -m http.server 8000
# then open http://localhost:8000
```
