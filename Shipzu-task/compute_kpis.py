
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import sys

BASE = Path(__file__).resolve().parent
CSV = BASE / "shipzu_sample_orders_IST(1).csv"
OUT = BASE / "ui"/  "Shipzu_Lite_Minimal_UI_Template(1)" / "submission.json"


if not CSV.exists():
    found = None
    for p in [BASE] + list(BASE.parents):
        for c in p.rglob("shipzu_sample_orders_IST*.csv"):
            found = c
            break
        if found:
            break
    if found:
        CSV = found
        print(f"Found CSV at: {CSV}")
    else:
        print(f"Missing CSV file at: {CSV}")
        sys.exit(1)

def parse_dt(s):

    try:
        return datetime.fromisoformat(s)
    except Exception:
        return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")

def to_ist_now_iso():
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).isoformat()

def main():
    rows = []
    with CSV.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            rows.append(r)

    total = len(rows)
    cancelled = 0
    delivered = 0
    rto_delivered = 0
    orders_at_risk = 0


    ist = timezone(timedelta(hours=5, minutes=30))
    now_ist = datetime.now(ist)
    window_start = now_ist - timedelta(days=7)
    delivered_last_7 = 0

    for r in rows:
        status = (r.get('current_status') or '').strip()
        if status == 'CANCELLED':
            cancelled += 1
        if status == 'DELIVERED':
            delivered += 1
        if status == 'RTO_DELIVERED':
            rto_delivered += 1

        try:
            dis = int(r.get('days_in_state') or 0)
        except Exception:
            dis = 0

        ndr_open_raw = r.get('ndr_open', '')
        ndr_open = str(ndr_open_raw).strip().lower() == 'true'

        if status == 'OUT_FOR_DELIVERY' and dis > 2:
            orders_at_risk += 1
        elif status == 'IN_TRANSIT' and dis > 5:
            orders_at_risk += 1
        elif status == 'NDR' and ndr_open and dis > 1:
            orders_at_risk += 1

        created_s = r.get('created_at')
        if created_s:
            try:
                dt = parse_dt(created_s)

                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=ist)

                dt_ist = dt.astimezone(ist)
                if status == 'DELIVERED' and dt_ist >= window_start:
                    delivered_last_7 += 1
            except Exception:
                pass

    denom = total - cancelled
    if denom <= 0:
        delivered_percent = 0.0
    else:
        delivered_percent = (delivered / denom) * 100.0


    denom2 = delivered + rto_delivered
    if denom2 <= 0:
        rto_percent = 0.0
    else:
        rto_percent = (rto_delivered / denom2) * 100.0


    drr = delivered_last_7 / 7.0

    payload = {
        "submitted_at_ist": to_ist_now_iso(),
        "kpi": {
            "delivered_percent": round(delivered_percent, 2),
            "rto_percent": round(rto_percent, 2),
            "orders_at_risk": orders_at_risk,
            "drr": round(drr, 3)
        },
        "rules_thresholds": {
            "delivered_percent": 85,
            "rto_percent": 8,
            "orders_at_risk": 20
        },
        "rules_triggers": []
    }

    thr = payload['rules_thresholds']
    triggers = []
    if payload['kpi']['delivered_percent'] < thr['delivered_percent']:
        triggers.append({
            "kpi": "delivered_percent",
            "actual": payload['kpi']['delivered_percent'],
            "target": thr['delivered_percent']
        })
    if payload['kpi']['rto_percent'] > thr['rto_percent']:
        triggers.append({
            "kpi": "rto_percent",
            "actual": payload['kpi']['rto_percent'],
            "target": thr['rto_percent']
        })
    if payload['kpi']['orders_at_risk'] > thr['orders_at_risk']:
        triggers.append({
            "kpi": "orders_at_risk",
            "actual": payload['kpi']['orders_at_risk'],
            "target": thr['orders_at_risk']
        })

    payload['rules_triggers'] = triggers

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('w', encoding='utf-8') as fh:
        json.dump(payload, fh, indent=2)

    print("Wrote submission.json to", OUT)
    print(json.dumps(payload, indent=2))

if __name__ == '__main__':
    main()
