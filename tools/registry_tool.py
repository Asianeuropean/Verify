r"""
registry_tool.py  (for the Director, not for the website)

Adds documents to verify/registry.json and changes their status.
Needs only Python 3.

Add a signed document:
    python registry_tool.py add --registry ..\verify\registry.json --pdf "signed.pdf" ^
        --id OMZL-2026-INV-004 --title "Invoice 004" --issued 2026-12-21 --signed-at "2026-12-21 10:05 CET"
    If signed.pdf.ots sits next to the PDF, it is copied to verify\proofs\ and linked.

Change a status or add the Bitcoin date (identify the document by the first 8+ characters of its hash):
    python registry_tool.py set --registry ..\verify\registry.json --sha 6a10a462 --status superseded --note "Replaced by version 2"
    python registry_tool.py set --registry ..\verify\registry.json --sha 6a10a462 --bitcoin-date 2026-12-21 --block 900000

Statuses: valid, superseded, revoked.
After each change, send the new registry.json (and any new .ots file) to the webmaster.
"""
import argparse, hashlib, json, shutil, sys
from datetime import date
from pathlib import Path


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, reg):
    reg["updated"] = date.today().isoformat()
    Path(p).write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--registry", required=True); a.add_argument("--pdf", required=True)
    a.add_argument("--id", required=True); a.add_argument("--title", required=True)
    a.add_argument("--issued", required=True); a.add_argument("--signed-at", default="")
    a.add_argument("--status", default="valid", choices=["valid", "superseded", "revoked"])
    s = sub.add_parser("set")
    s.add_argument("--registry", required=True); s.add_argument("--sha", required=True)
    s.add_argument("--status", choices=["valid", "superseded", "revoked"]); s.add_argument("--note")
    s.add_argument("--bitcoin-date"); s.add_argument("--block")
    n = ap.parse_args()
    reg = load(n.registry)
    if n.cmd == "add":
        h = sha256(n.pdf)
        if any(d["sha256"] == h for d in reg["documents"]):
            sys.exit("Already registered: " + h)
        entry = {"id": n.id, "title": n.title, "issued": n.issued, "signed_at": n.signed_at, "sha256": h,
                 "status": n.status, "note": "", "proof": "", "bitcoin": {"status": "pending", "date": "", "block": ""}}
        ots = Path(str(n.pdf) + ".ots")
        if ots.exists():
            dest = Path(n.registry).parent / "proofs" / f"{n.id}_{h[:8]}.pdf.ots"
            dest.parent.mkdir(exist_ok=True); shutil.copy(ots, dest)
            entry["proof"] = f"proofs/{dest.name}"
        reg["documents"].append(entry); save(n.registry, reg); print("Added", n.id, h)
    else:
        hits = [d for d in reg["documents"] if d["sha256"].startswith(n.sha.lower())]
        if len(hits) != 1:
            sys.exit(f"{len(hits)} documents match that hash start. Use more characters.")
        d = hits[0]
        if n.status: d["status"] = n.status
        if n.note is not None: d["note"] = n.note
        if n.bitcoin_date:
            d["bitcoin"] = {"status": "confirmed", "date": n.bitcoin_date, "block": n.block or ""}
        save(n.registry, reg); print("Updated", d["id"], d["sha256"][:8])


if __name__ == "__main__":
    main()
