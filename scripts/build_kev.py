#!/usr/bin/env python3
"""
Build kev.json for the FM Cybersecurity tracker from the official
CISA Known Exploited Vulnerabilities (KEV) feed.

Runs daily in GitHub Actions. No external dependencies (standard library only).
If the feed can't be fetched or looks wrong, it leaves the existing kev.json
untouched so the site never shows broken data.
"""
import json
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FEED_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"
OUT = Path(__file__).resolve().parent.parent / "kev.json"
HOW_MANY = 14  # newest additions to show

# keyword -> "crit" (otherwise "high"); everything in KEV is actively exploited
CRIT_KEYWORDS = (
    "remote code execution", "code execution", "command injection", " rce",
    "deserialization", "deserialisation", "authentication bypass", "auth bypass",
    "buffer overflow", "signature", "hard-coded", "hardcoded", "use of hard",
    "arbitrary file upload", "unrestricted upload", "sql injection",
)


def severity(name: str, desc: str) -> str:
    blob = (name + " " + desc).lower()
    return "crit" if any(k in blob for k in CRIT_KEYWORDS) else "high"


def vendor_label(vendor: str, product: str) -> str:
    """Combine vendor + product without silly repetition ('Acronis Acronis Backup')."""
    vendor = (vendor or "").strip()
    product = (product or "").strip()
    if product and vendor and product.lower().startswith(vendor.lower()):
        return product
    if vendor and product:
        return f"{vendor} {product}"
    return vendor or product or "Unknown vendor"


def short_type(name: str, vendor: str, product: str, label: str) -> str:
    """Turn 'Cisco ASA/FTD Heap-based Buffer Overflow Vulnerability' into
    'Heap-based Buffer Overflow'."""
    t = (name or "").strip()
    # strip any leading vendor/product wording, longest first
    prefixes = sorted({label, f"{vendor} {product}", vendor, product}, key=len, reverse=True)
    for prefix in prefixes:
        if prefix and t.lower().startswith(prefix.lower()):
            t = t[len(prefix):].strip()
            break
    if t.endswith("Vulnerability"):
        t = t[: -len("Vulnerability")].strip()
    return t or "Actively exploited flaw"


def fetch(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "fm-cyber-tracker/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    try:
        data = fetch(FEED_URL)
        vulns = data.get("vulnerabilities", [])
        if not isinstance(vulns, list) or not vulns:
            print("Feed had no vulnerabilities; leaving kev.json unchanged.")
            return 0

        vulns.sort(key=lambda v: (v.get("dateAdded", ""), v.get("cveID", "")), reverse=True)

        items = []
        for v in vulns[:HOW_MANY]:
            vendor = (v.get("vendorProject") or "").strip()
            product = (v.get("product") or "").strip()
            name = v.get("vulnerabilityName") or ""
            desc = (v.get("shortDescription") or "").strip()
            label = vendor_label(vendor, product)
            items.append({
                "cve": v.get("cveID", ""),
                "vendor": label,
                "type": short_type(name, vendor, product, label),
                "sev": severity(name, desc),
                "date": v.get("dateAdded", ""),
                "what": desc,
            })

        out = {
            "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "source": "CISA Known Exploited Vulnerabilities (KEV) catalog",
            "items": items,
        }
        OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote {len(items)} items to {OUT.name} (updated {out['updated']}).")
        return 0
    except Exception as e:  # noqa: BLE001 - never crash the daily job
        print(f"Could not refresh KEV data ({e}); leaving kev.json unchanged.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
