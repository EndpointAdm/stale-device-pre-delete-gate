#!/usr/bin/env python3
"""Offline stale/duplicate device pre-delete gate. NEVER deletes anything.

Reads an Intune/Entra device CSV export and flags records that must not
be wiped/retired/deleted until a human clears the gate. No tenant calls,
no credentials, no deletion code paths at all.
"""
import argparse, csv, sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

def parse_date(value):
    value = (value or "").strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y", "%d/%m/%Y"):
        try: return datetime.strptime(value[:19], fmt).date()
        except ValueError: pass
    return None

def flag_rows(rows, stale_days, today=None):
    today = today or date.today()
    serials = Counter((r.get("serial") or "").strip() for r in rows if (r.get("serial") or "").strip())
    names = Counter((r.get("device_name") or "").strip().lower() for r in rows if (r.get("device_name") or "").strip())
    out = []
    for r in rows:
        flags = []
        if (r.get("legal_hold") or "").strip().lower() in ("yes", "true", "1", "hold"):
            flags.append("STOP legal hold — do not wipe/retire/delete")
        last = parse_date(r.get("last_check_in") or r.get("last_activity") or "")
        if last is None: flags.append("last check-in unknown/unparseable")
        elif (today - last).days >= stale_days: flags.append(f"stale {(today-last).days}d (>= {stale_days}d)")
        serial = (r.get("serial") or "").strip()
        if serial and serials[serial] > 1: flags.append(f"duplicate serial x{serials[serial]}")
        name = (r.get("device_name") or "").strip().lower()
        if name and names[name] > 1: flags.append(f"duplicate device name x{names[name]}")
        escrow = (r.get("recovery_key_escrowed") or "").strip().lower()
        if escrow not in ("yes", "true", "1"):
            flags.append("recovery-key escrow unknown/not confirmed — verify before any wipe (never store keys here)")
        if not (r.get("owner") or "").strip(): flags.append("owner blank — confirm before action")
        gate = "STOP" if any(f.startswith("STOP") for f in flags) else ("REVIEW" if flags else "CLEAR for human decision")
        out.append({**r, "gate": gate, "flags": "; ".join(flags)})
    return out

def main(argv=None):
    p = argparse.ArgumentParser(description="Offline stale-device pre-delete gate (never deletes).")
    p.add_argument("csv_in"); p.add_argument("--stale-days", type=int, default=90)
    p.add_argument("--csv", default="device-gate.csv"); p.add_argument("--md", default="device-gate.md")
    a = p.parse_args(argv)
    try:
        with open(a.csv_in, newline="", encoding="utf-8-sig") as fh: rows = list(csv.DictReader(fh))
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    out = flag_rows(rows, a.stale_days)
    fields = (list(rows[0].keys()) + ["gate", "flags"]) if rows else ["device_name", "gate", "flags"]
    with open(a.csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(out)
    counts = Counter(r["gate"] for r in out)
    lines = ["# Stale-device pre-delete gate (offline, read-only)", "",
             "This report deletes nothing. A human decides wipe vs retire vs delete, in that order of preference, after evidence export.", ""]
    lines += [f"- {k}: {v}" for k, v in sorted(counts.items())]
    lines += ["", "| Device | Serial | Gate | Flags |", "|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r.get('device_name','')} | {r.get('serial','')} | {r['gate']} | {r['flags']} |")
    Path(a.md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(out)} devices gated {dict(counts)} -> {a.csv}, {a.md} (nothing deleted)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
