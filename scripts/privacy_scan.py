#!/usr/bin/env python3
"""Privacy scan of this folder (and a file listing of the screenshots folder). Exit code 1 if anything outside the allow-list is found.
Looks for: Snowflake account URLs / identifiers, emails, phone numbers, street addresses, real-person and employer/client names,
credentials and key material, and any agency branding Sean asked to remove. Usage: python3 scripts/privacy_scan.py [screenshots_dir]"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = sys.argv[1] if len(sys.argv) > 1 else "/workspace/snowflake-fpa-forecast-build/showcase"
SKIP_DIRS = {"__pycache__", ".git"}
PATTERNS = {
    "snowflake account url / id": r"(?i)txkumcx|keb25391|app\.snowflake\.com|snowflakecomputing\.com|\.snowflakecomputing",
    "email address": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "phone number": r"(?<![\d.])(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\d.])",
    "street address / home city": r"(?i)\b\d{2,5}\s+[A-Z][a-z]+\s+(St|Street|Ave|Avenue|Ct|Court|Rd|Road|Blvd|Dr|Drive|Ln|Lane)\b|Lombard|La Lanne|Roseville|Los Altos",
    "employer / client / private name": r"(?i)onscale|neato|highspring|stoffel(?<!sean stoffel)|nydal|\bmize\b|hanou|tyra\b|jefferson capital|unifin|redox",
    "agency branding": r"(?i)" + "20" + "/" + "20|" + "2020" + "solutions",   # built from parts so this scanner file itself has no hit
    "credential / key material": r"(?i)password\s*[:=]\s*\S+|passwd\s*[:=]|api[_-]?key\s*[:=]|secret\s*[:=]\s*\S+|token\s*[:=]\s*[A-Za-z0-9_\-]{12,}|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-",
}
ALLOW = {  # (pattern name, regex of the matched text) that were reviewed and are fine
    "email address": [r"^$"],
    "employer / client / private name": [r"(?i)^sean stoffel$"],
}
hits, scanned = [], 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP_DIRS]
    for f in fn:
        p = os.path.join(dp, f)
        if os.path.abspath(p) == os.path.abspath(__file__):
            continue
        try:
            text = open(p, encoding="utf-8").read()
        except Exception:
            continue
        scanned += 1
        for name, rx in PATTERNS.items():
            for m in re.finditer(rx, text):
                if any(re.search(a, m.group(0)) for a in ALLOW.get(name, [])):
                    continue
                hits.append((name, os.path.relpath(p, ROOT), text.count("\n", 0, m.start()) + 1, m.group(0)[:60]))
# "Sean Stoffel" and the public GitHub handle "seanstoffel-stack" are allowed; any other use of the surname is caught above.
def _ok_line(line):
    line = line.lower().replace("seanstoffel-stack", "")
    return "stoffel" not in line.replace("sean stoffel", "")
hits = [h for h in hits if not (h[0].startswith("employer") and h[3].lower() == "stoffel" and _ok_line(open(os.path.join(ROOT, h[1]), encoding="utf-8").read().splitlines()[h[2] - 1]))]
print("scanned %d text files under %s" % (scanned, os.path.basename(ROOT)))
for h in hits[:200]:
    print("HIT  %-34s %s:%d  %r" % h)
print("%d hit(s)" % len(hits))
if os.path.isdir(SHOTS):
    names = sorted(os.listdir(SHOTS))
    print("\nscreenshots folder listing (%d files): %s" % (len(names), ", ".join(names)))
    bad = [n for n in names if re.search(PATTERNS["snowflake account url / id"], n) or re.search(PATTERNS["email address"], n)]
    print("file names with identifiers: %d" % len(bad))
sys.exit(1 if hits else 0)
