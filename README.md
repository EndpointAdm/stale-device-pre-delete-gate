# Stale Device Pre-Delete Gate

Offline stale/duplicate device pre-delete gate for Intune/Entra CSV exports — flags legal hold, duplicates, escrow-unknown. Never deletes.

By EndpointAdm. Offline tool: **no Microsoft tenant, no credentials, no network calls.** Python 3 standard library only.

## What it does

Reads an Intune/Entra device CSV export (device_name,serial,owner,last_check_in,legal_hold,recovery_key_escrowed) and flags stale devices, duplicate serials/names, legal-hold STOP, blank owner, and unknown recovery-key escrow. Outputs a gate report: STOP / REVIEW / CLEAR for human decision.

## Run

```bash
python3 device_gate.py examples/devices.csv --stale-days 90
```

Exit codes and options: `python3 <tool>.py --help` (see file in this repo).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Honest limitations

Read-only by design: there is no deletion code path and no tenant connection. 'CLEAR' means no flag fired, not that deletion is approved. Export evidence first, confirm owner and escrow, and prefer retire over wipe/delete where policy allows. Never put recovery keys in the CSV.

Not live-tenant tested. Adapt to your environment, pilot ring first, and verify against current Microsoft Learn guidance before production use.
