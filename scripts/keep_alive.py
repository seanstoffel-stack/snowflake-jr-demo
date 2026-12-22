#!/usr/bin/env python3
"""Keep the Streamlit Community Cloud demo awake with headless Chromium.

Plain curl cannot follow Streamlit Cloud's 303 cookie dance, open the app WebSocket, or click the
sleep-page wake button. Usage: python3 scripts/keep_alive.py [--url URL] [--timeout SECONDS]
"""
import argparse, asyncio, re, sys, time

DEFAULT_URL = "https://jr-fpa-demo.streamlit.app/"
WAKE_RE = re.compile(r"yes,\s*get this app back up", re.I)
CONTENT_MARKERS = ("snowflake jr", "executive dashboard")
SLEEP_MARKERS = ("gone to sleep", "get this app back up")


def parse_args():
    p = argparse.ArgumentParser(description="Open the Streamlit demo in headless Chromium and confirm it rendered.")
    p.add_argument("--url", default=DEFAULT_URL)
    p.add_argument("--timeout", type=float, default=120, help="seconds to wait for rendered app content")
    return p.parse_args()


def scopes(page):
    """Main page plus every frame, including iframe[title=streamlitApp]."""
    frames = list(page.frames)
    return frames if frames else [page]


async def scope_text(scope):
    try:
        return await scope.locator("body").inner_text()
    except Exception:
        return ""


async def find_wake_button(page):
    for scope in scopes(page):
        try:
            loc = scope.locator('[data-testid="wakeup-button-viewer"]')
            if await loc.count():
                return loc.first
            loc = scope.get_by_role("button", name=WAKE_RE)
            if await loc.count():
                return loc.first
            loc = scope.get_by_text(WAKE_RE)
            if await loc.count():
                return loc.first
        except Exception:
            continue
    try:
        iframe = page.frame_locator('iframe[title="streamlitApp"]')
        loc = iframe.locator('[data-testid="wakeup-button-viewer"]')
        if await loc.count():
            return loc.first
        loc = iframe.get_by_role("button", name=WAKE_RE)
        if await loc.count():
            return loc.first
    except Exception:
        pass
    return None


async def rendered_content(page):
    texts = []
    for scope in scopes(page):
        text = await scope_text(scope)
        if text:
            texts.append(text)
        try:
            loc = scope.locator('[data-testid="stAppViewContainer"]')
            if await loc.count():
                app_text = (await loc.first.inner_text()).strip()
                low = app_text.lower()
                if len(app_text) >= 200 and not any(m in low for m in SLEEP_MARKERS):
                    return True
        except Exception:
            pass
    blob = "\n".join(texts).lower()
    if any(m in blob for m in SLEEP_MARKERS) and not any(m in blob for m in CONTENT_MARKERS):
        return False
    return any(m in blob for m in CONTENT_MARKERS)


async def diagnostic(page):
    bits = ["final_url=%s" % page.url, "frames=%d" % len(page.frames)]
    snippets = []
    for scope in scopes(page):
        t = (await scope_text(scope)).strip().replace("\n", " ")
        if t:
            snippets.append(t[:180])
    bits.append("text=%r" % (" | ".join(snippets)[:400] if snippets else ""))
    return "; ".join(bits)


async def main():
    args = parse_args()
    timeout = max(1.0, float(args.timeout))
    started = time.monotonic()
    state = "awake"
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1440, "height": 1000})
        try:
            await page.goto(args.url, wait_until="domcontentloaded", timeout=int(timeout * 1000))
            deadline = started + timeout
            while time.monotonic() < deadline:
                btn = await find_wake_button(page)
                if btn is not None:
                    try:
                        await btn.click(timeout=5000)
                        state = "woke_from_sleep"
                        await page.wait_for_timeout(1000)
                    except Exception:
                        pass
                    continue
                if await rendered_content(page):
                    elapsed = time.monotonic() - started
                    print("keep-alive ok: url=%s state=%s elapsed=%.1fs" % (args.url, state, elapsed))
                    await browser.close()
                    return 0
                await page.wait_for_timeout(500)
            elapsed = time.monotonic() - started
            print("keep-alive failed: url=%s state=%s elapsed=%.1fs; rendered app content not verified (%s)" % (
                args.url, state, elapsed, await diagnostic(page)))
            await browser.close()
            return 1
        except Exception as e:
            elapsed = time.monotonic() - started
            print("keep-alive failed: url=%s state=%s elapsed=%.1fs; %s" % (args.url, state, elapsed, str(e)[:300]))
            try:
                await browser.close()
            except Exception:
                pass
            return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
