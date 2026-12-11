"""Bounded actual public Chromium checks; no account or persisted server writes."""
import json
import time
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect

BASE = "https://healthcar-telemetry.onrender.com"


def run():
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for width in (1440, 390):
                ctx = browser.new_context(viewport={"width": width, "height": 900}, locale="en-US")
                errors, blocked, posts, responses, failures = [], [], [], [], []

                def guard(route):
                    req = route.request
                    if req.method in ("GET", "HEAD", "OPTIONS"):
                        route.continue_()
                    elif req.method == "POST" and req.url == BASE + "/api/analyze":
                        posts.append(req.url)
                        route.continue_()
                    else:
                        blocked.append(req.method)
                        route.abort()

                ctx.route("**/*", guard)
                page = ctx.new_page()
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("response", lambda res: responses.append({"status": res.status, "path": urlsplit(res.url).path}) if res.url == BASE + "/api/analyze" else None)
                page.on("requestfailed", lambda req: failures.append({"path": urlsplit(req.url).path, "failure": req.failure}) if req.url == BASE + "/api/analyze" else None)
                page.set_default_timeout(30000)
                try:
                    response = page.goto(BASE + "/cockpit", wait_until="domcontentloaded", timeout=90000)
                    assert response.status == 200 and page.url == BASE + "/cockpit"
                    expect(page.locator("#source")).to_have_text("No measurements")
                    expect(page.locator("#components button")).to_have_count(5)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
                    started = time.monotonic()
                    page.locator("#tour-start").click()
                    # Public service is a network dependency. Bound the wait explicitly;
                    # Playwright expect defaults to 5s, independent of page.set_default_timeout.
                    expect(page.locator("#tour-progress")).to_have_text("Step 1 / 6", timeout=45000)
                    startup_seconds = round(time.monotonic() - started, 3)
                    assert responses == [{"status": 200, "path": "/api/analyze"}], responses
                    expect(page.locator("#source")).to_contain_text("Illustrative simulated sample")
                    expect(page.locator("#tour-next")).to_be_enabled()
                    page.locator("#tour-next").click()
                    expect(page.locator("#detail-mode-label")).to_contain_text("Thermal · isolated")
                    page.locator("#tour-next").click()
                    expect(page.locator("#check-rows article")).to_have_count(5)
                    page.locator("#tour-next").click()
                    expect(page.locator("#timeline-controls")).to_be_visible()
                    expect(page.locator("#state")).to_contain_text("Displayed deviation")
                    page.locator("#tour-next").click()
                    expect(page.locator("#prediction-panel")).to_be_visible()
                    page.locator("#tour-next").click()
                    expect(page.locator("#assistant-status")).to_contain_text("Synthetic preview")
                    expect(page.locator("#create-task")).to_be_disabled()
                    page.locator("#tour-back").click()
                    expect(page.locator("#tour-progress")).to_have_text("Step 5 / 6")
                    page.locator("#tour-next").click()
                    page.locator("#tour-next").click()
                    expect(page.locator("#tour-panel")).to_be_hidden()
                    expect(page.locator("#source")).to_have_text("No measurements")
                    page.locator("#cockpit-nav button[data-view=alerts]").click()
                    expect(page.locator("#cockpit-alert-panel")).to_be_visible()
                    for order in ("workflow", "newest", "selected_first"):
                        page.locator("#cockpit-alert-order").select_option(order)
                        expect(page.locator("#cockpit-alert-order")).to_have_value(order)
                        expect(page.locator("#cockpit-alert-export")).to_be_disabled()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2")
                    # No stored reports: only an empty local garage may have been initialized.
                    assert page.evaluate("""() => {
                        const g = JSON.parse(localStorage.getItem('healthcar.garage.v1') || '{}');
                        return (g.vehicles || []).every(v => !(v.reports || []).length && !(v.tasks || []).length);
                    }""")
                    assert len(posts) == 1, posts
                    assert not blocked, blocked
                    assert not errors, errors
                    results.append({"width": width, "guided_steps": 6, "demo_startup_seconds": startup_seconds, "alert_order_controls": 3, "synthetic_analysis_requests": 1, "no_saved_reports": True, "page_errors": 0, "status": "PASS"})
                except Exception:
                    print(json.dumps({"public_browser": "FAIL", "width": width,
                        "analysis_responses": responses, "analysis_failures": failures,
                        "page_errors": errors, "blocked_methods": blocked,
                        "tour_progress": page.locator("#tour-progress").text_content(timeout=2000),
                        "data_status": page.locator("#data-status").text_content(timeout=2000)}, sort_keys=True), flush=True)
                    raise
                finally:
                    ctx.close()
        finally:
            browser.close()
    print(json.dumps({"public_browser": "PASS_SCOPED", "results": results, "live_session": "NOT_RUN", "cloud_account": "NOT_RUN", "alert_order_with_saved_reports": "NOT_RUN", "field_validation": False}, sort_keys=True))


if __name__ == "__main__":
    run()
