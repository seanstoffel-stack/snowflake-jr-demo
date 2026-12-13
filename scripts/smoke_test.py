#!/usr/bin/env python3
"""Smoke test: load every page of the running app in a headless browser and check it rendered with no exception.

PASS for a page = its own H1 title is the expected one, there is no Streamlit exception box, no "not loaded yet" empty state,
and the page has real content. Needs the app running (streamlit run app.py --server.port 8601) and Playwright:
    python3 scripts/smoke_test.py [base_url] [screenshot_dir] [--width 1440]
"""
import asyncio, os, sys

BASE = "http://localhost:8601"
SHOTS = None
WIDTH = 1440
args = [a for a in sys.argv[1:]]
if "--width" in args:
    i = args.index("--width"); WIDTH = int(args[i + 1]); del args[i:i + 2]
if args: BASE = args[0].rstrip("/")
if len(args) > 1: SHOTS = args[1]

PAGES = [  # (url path, exact page title, i.e. the page's own H1)
    ("", "About this demo"), ("dashboard", "Executive dashboard"), ("pnl", "Income statement"),
    ("statements", "Financial statements explorer"), ("gaap", "GAAP vs non-GAAP"), ("bridge", "GAAP to non-GAAP bridge"),
    ("cash", "Cash & balance sheet"), ("revenue", "Revenue"), ("board_pack", "Board pack"),
    ("plan_compare", "Budget cases & forecasts"), ("line_items", "Line-item planning"), ("scenarios", "Scenario planning"),
    ("headcount", "Workforce planning"), ("headcount_detail", "Headcount detail"), ("opex", "Operating expense sheet"),
    ("cloud", "Cloud spend"), ("assets", "Fixed assets"), ("assumptions", "Assumptions"), ("ml", "ML forecast & anomalies"),
    ("Close_and_controls", "Close & controls"), ("Reconciliations", "Reconciliations & journal review"),
    ("Payables_and_P2P", "Payables & procure-to-pay"), ("Collections_and_revenue", "Collections & revenue"),
    ("journals", "Journal entries"), ("revrec", "Revenue recognition"), ("leases", "Leases & prepaids"), ("tax", "Tax"), ("treasury", "Treasury"), ("consolidation", "Consolidation"),
    ("master_data", "Master data"), ("versions", "Version management"), ("security", "Users, roles & SOX"),
    ("mentions", "Comments & mentions"), ("agent", "Recorded agent answers"),
]
BAD = ("not loaded yet", "Run the setup scripts", "No data for the selected filters", "could not answer")


async def main():
    from playwright.async_api import async_playwright
    fails = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": WIDTH, "height": 1000})
        for path, must in PAGES:
            problems = []
            try:
                await pg.goto("%s/%s" % (BASE, path), wait_until="domcontentloaded")
                await pg.wait_for_selector('[data-testid="stMain"]', timeout=30000)
                await pg.wait_for_timeout(2500)
                for _ in range(40):                       # wait until the script run finished
                    if await pg.locator('[data-testid="stStatusWidget"]').count() == 0:
                        break
                    await pg.wait_for_timeout(500)
                await pg.wait_for_timeout(800)
                text = await pg.locator('[data-testid="stMain"]').inner_text()
                exc = await pg.locator('[data-testid="stException"]').count()
                if await pg.get_by_text("Page not found").count(): problems.append("'Page not found' dialog")
                if exc: problems.append("%d exception box(es): %s" % (exc, (await pg.locator('[data-testid="stException"]').first.inner_text())[:200].replace("\n", " ")))
                h1 = (await pg.locator(".sj-title h1").first.inner_text()).strip() if await pg.locator(".sj-title h1").count() else ""
                if h1 != must: problems.append("page title is %r, expected %r" % (h1, must))
                for s in BAD:
                    if s.lower() in text.lower(): problems.append("empty-state text: %r" % s)
                if len(text) < 300: problems.append("page looks empty (%d chars)" % len(text))
                if SHOTS:
                    os.makedirs(SHOTS, exist_ok=True)
                    await pg.screenshot(path=os.path.join(SHOTS, "%s.png" % (path or "about")), full_page=True)
            except Exception as e:
                problems.append("load error: %s" % str(e)[:200])
            print(("PASS " if not problems else "FAIL ") + (path or "(home: about)") + ("" if not problems else "  <- " + "; ".join(problems)))
            fails += bool(problems)
        await b.close()
    print("\n%d of %d pages passed" % (len(PAGES) - fails, len(PAGES)))
    sys.exit(1 if fails else 0)


asyncio.run(main())
