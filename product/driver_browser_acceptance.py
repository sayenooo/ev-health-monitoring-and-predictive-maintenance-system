"""Actual browser exercise of Driver Mode against the local WSGI service."""
import threading
from pathlib import Path
from wsgiref.simple_server import make_server
from playwright.sync_api import sync_playwright, expect
from app import application

def run():
    out=Path("driver-browser-artifacts");out.mkdir(exist_ok=True)
    server=make_server("127.0.0.1",0,application)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    base=f"http://127.0.0.1:{server.server_port}"
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for width in (1440,390):
                ctx=browser.new_context(viewport={"width":width,"height":900})
                page=ctx.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(base+"/driver")
                expect(page.locator("#headline")).to_have_text("Ready for a check")
                expect(page.locator(".vehicle-art img")).to_be_visible()
                assert page.locator(".vehicle-art img").evaluate("(img) => img.complete && img.naturalWidth === 480")
                expect(page.locator(".top nav a")).to_have_count(3)
                page.screenshot(path=str(out/f"driver-empty-{width}.png"),full_page=False)
                expect(page.locator(".system")).to_have_count(5)
                expect(page.locator("#available")).to_have_text("—")
                expect(page.locator("#analyze")).to_be_disabled()
                with page.expect_response(lambda r:r.url==base+"/api/analyze" and r.status==200):
                    page.locator("#demo").click()
                expect(page.locator("#headline")).to_have_text("Review needed")
                expect(page.locator("#source")).to_contain_text("not real EV telemetry")
                expect(page.locator("#available")).to_have_text("5/5")
                expect(page.locator("#review")).to_have_text("1")
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                page.screenshot(path=str(out/f"driver-{width}.png"),full_page=False)
                page.locator("#next-action").click()
                expect(page.locator("#detail-content")).to_contain_text("43 °C")
                expect(page.locator("#detail-content")).to_contain_text("not a confirmed fault")
                page.locator("#close-detail").click()
                expect(page.locator("#detail")).to_be_hidden()
                page.locator("#csv").set_input_files({"name":"partial.csv","mimeType":"text/csv","buffer":b"t_s,battery_v\n0,370\n10,380"})
                page.locator("#analyze").click()
                expect(page.locator("#headline")).to_have_text("Measurements incomplete")
                expect(page.locator("#source")).to_contain_text("Uploaded CSV")
                expect(page.locator("#available")).to_have_text("1/5")
                expect(page.locator('[data-key="battery_v"]')).to_contain_text("No limit set")
                page.locator("summary").click()
                page.locator('input[name="battery_v_max"]').fill("375")
                page.locator("#apply").click()
                expect(page.locator("#headline")).to_have_text("Review needed")
                expect(page.locator("#review")).to_have_text("1")
                page.locator("#csv").set_input_files({"name":"bad.csv","mimeType":"text/csv","buffer":b"t_s,battery_v\n0,nan"})
                page.locator("#analyze").click()
                expect(page.locator("#error")).to_be_visible()
                expect(page.locator("#available")).to_have_text("—")
                page.locator("#reset").click()
                expect(page.locator("#headline")).to_have_text("Ready for a check")
                expect(page.locator("#error")).to_be_hidden()
                assert not errors,errors
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                page.get_by_role("link",name="Research mode").click()
                expect(page).to_have_url(base+"/cockpit")
                page.get_by_role("link",name="Driver mode",exact=True).click()
                expect(page).to_have_url(base+"/driver")
                expect(page.locator("#headline")).to_have_text("Ready for a check")
                page.goto(base+"/")
                page.locator('#hc-navigation a[href="/driver"]').evaluate("(link) => { if (!link.getClientRects().length) document.getElementById('hc-nav-toggle').click(); }")
                page.locator('#hc-navigation a[href="/driver"]').click()
                expect(page).to_have_url(base+"/driver")
                expect(page.locator("#headline")).to_have_text("Ready for a check")
                assert not errors,errors
                ctx.close()
                print(f"PASS: Driver Mode sample, detail, CSV, limits, error reset, no overflow at {width}px")
            browser.close()
    finally:server.shutdown();server.server_close();thread.join()

if __name__=="__main__":run()
