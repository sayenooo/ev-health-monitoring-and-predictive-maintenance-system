"""Synthetic browser acceptance against an isolated real HTTP server."""
import os
import sys
import tempfile
import threading
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import WSGIServer, make_server
from playwright.sync_api import sync_playwright, expect

class ThreadedServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True

def run():
    artifacts = Path("product-browser-artifacts")
    artifacts.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["HEALTHCAR_LIVE_DB"] = str(Path(tmp)/"live.sqlite")
        os.environ["HEALTHCAR_CLOUD_ENABLED"] = "false"
        from app import application
        server = make_server("127.0.0.1", 0, application, server_class=ThreadedServer)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                ctx = browser.new_context(viewport={"width":1440,"height":900},accept_downloads=True)
                page = ctx.new_page()
                errors=[]
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.set_default_timeout(15000)
                def go(path):
                    response=page.goto(base+path,wait_until="domcontentloaded")
                    assert response.status==200,(path,response.status)
                    expect(page.locator(".hc-shell")).to_be_visible()
                def snap(name):
                    page.screenshot(path=str(artifacts/(name+".png")),full_page=True)
                go("/guide")
                expect(page.get_by_role("heading",name="Start with a sample")).to_be_visible()
                page.get_by_role("link",name="Open garage",exact=True).click()
                expect(page.locator("#garage-name")).to_be_visible()
                go("/")
                expect(page.locator("#connection")).to_have_text("API online")
                page.locator("#garage-name").fill("Synthetic acceptance EV")
                page.get_by_role("button",name="Add vehicle",exact=True).click()
                expect(page.locator("#hc-vehicle-name")).to_have_text("Synthetic acceptance EV")
                # Actual uploaded fixture, not the illustrative generator. No persistence.
                page.locator("#upload").set_input_files({"name":"fixture.csv","mimeType":"text/csv","buffer":b"t_s,battery_v,coolant_temp_c\n0,370,30\n10,380,\n20,390,35"})
                expect(page.locator("#source")).to_contain_text("Uploaded CSV")
                page.locator("#battery_v-max").fill("375")
                page.locator("#analyze").click()
                expect(page.locator("#rows")).to_have_text("3")
                expect(page.locator("#breaches")).to_have_text("2")
                with page.expect_download() as fixture_download:
                    page.locator("#export").click()
                import json
                exported=json.loads(Path(fixture_download.value.path()).read_text())
                assert exported["source"]=="Uploaded CSV — user-provided measurements"
                assert exported["channels"]["coolant_temp_c"]["missing"]==1
                page.locator("#battery_v-min").fill("400")
                expect(page.locator("#export")).to_be_disabled()
                expect(page.locator("#save-report")).to_be_disabled()
                page.locator("#analyze").click()
                expect(page.locator("#status")).to_contain_text("Invalid CSV or limits.")
                expect(page.locator("#rows")).to_have_text("—")
                expect(page.locator("#export")).to_be_disabled()
                page.locator("#upload").set_input_files({"name":"invalid.csv","mimeType":"text/csv","buffer":b"t_s,battery_v\n0,nan"})
                expect(page.locator("#source")).to_contain_text("Uploaded CSV")
                page.locator("#analyze").click()
                expect(page.locator("#status")).to_contain_text("Invalid CSV or limits.")
                expect(page.locator("#save-report")).to_be_disabled()
                # Delayed successful response must not overwrite changed input.
                page.locator("#sample").click()
                held=[]
                page.route("**/api/analyze",lambda route:held.append(route))
                page.locator("#analyze").click()
                for _ in range(50):
                    if held:break
                    page.wait_for_timeout(100)
                assert len(held)==1
                page.locator("#coolant_temp_c-max").fill("40")
                held[0].fulfill(status=200,content_type="application/json",body=json.dumps(exported))
                page.unroute("**/api/analyze")
                expect(page.locator("#status")).to_contain_text("Limits changed")
                expect(page.locator("#export")).to_be_disabled()
                page.locator("#sample").click()
                page.locator("#analyze").click()
                expect(page.locator("#rows")).to_have_text("48")
                expect(page.locator("#save-report")).to_be_enabled()
                with page.expect_download() as download:
                    page.locator("#export").click()
                assert download.value.suggested_filename.endswith(".json")
                page.locator("#save-report").click()
                expect(page.locator("#hc-reports")).to_have_text("1")
                expect(page.locator("#hc-report-context")).to_contain_text("Illustrative")
                snap("01-dashboard")
                response=page.goto(base+"/cockpit")
                assert response.status==200
                expect(page.locator("#vehicle-name")).to_have_text("Synthetic acceptance EV")
                expect(page.locator("#source")).to_contain_text("Illustrative")
                page.locator("#components").get_by_role("button",name="Thermal").click()
                expect(page.locator("#value")).to_contain_text("°C")
                expect(page.locator("#create-task")).to_be_enabled()
                page.locator("#theme").click()
                expect(page.locator("html")).to_have_attribute("data-theme","light")
                page.locator("#theme").click()
                page.locator("#sample").click()
                expect(page.locator("#source")).to_contain_text("Illustrative simulated sample")
                expect(page.locator("#create-task")).to_be_disabled()
                expect(page.locator("#data-status")).to_contain_text("not stored")
                page.locator("#return-saved").click()
                expect(page.locator("#vehicle-name")).to_have_text("Synthetic acceptance EV")
                snap("12-cockpit")
                go("/vehicle")
                expect(page.locator("#source")).to_contain_text("Illustrative")
                expect(page.locator("#mesh polygon").first).to_be_visible()
                page.locator("#components").get_by_role("button",name="Thermal").click()
                expect(page.locator("#component")).to_have_text("Thermal")
                expect(page.locator("#value")).to_contain_text("°C")
                page.locator("#yaw").focus()
                page.keyboard.press("ArrowRight")
                page.locator("#shell").click()
                snap("02-vehicle")
                go("/alerts")
                expect(page.locator("#vehicle-context")).to_contain_text("Synthetic acceptance EV")
                expect(page.locator("#events article").first).to_contain_text("Illustrative")
                page.get_by_role("button",name="Create review task").first.click()
                expect(page.locator('#events article[data-task="open"]')).to_have_count(1)
                page.locator("#task").select_option("open")
                expect(page.locator("#events article")).to_have_count(1)
                with page.expect_download() as queue_download:
                    page.locator("#export").click()
                assert queue_download.value.suggested_filename=="healthcar-review-queue.json"
                snap("10-alert-center")
                go("/maintenance")
                expect(page.locator("#tasks article")).to_have_count(1)
                page.locator("#tasks select").first.select_option("in_progress")
                page.locator("#tasks textarea").first.fill("Synthetic acceptance note")
                page.get_by_role("button",name="Save changes").first.click()
                expect(page.locator("#tasks select")).to_have_value("in_progress")
                page.reload()
                expect(page.locator("#tasks textarea")).to_have_value("Synthetic acceptance note")
                snap("03-maintenance")
                go("/reports")
                expect(page.locator("#report-name")).to_have_text("Synthetic acceptance EV")
                expect(page.locator("#report-source")).to_contain_text("Illustrative")
                expect(page.locator("#report-channels tr")).to_have_count(5)
                expect(page.locator("#report-tasks")).to_contain_text("in progress")
                expect(page.locator("#report-tasks")).not_to_contain_text("Synthetic acceptance note")
                with page.expect_download() as report_download:
                    page.locator("#export-report").click()
                assert report_download.value.suggested_filename=="healthcar-measurement-report.json"
                snap("09-reports-center")
                go("/")
                expect(page.locator("#hc-tasks")).to_have_text("1")
                page.locator("#garage-name").fill("Second synthetic EV")
                page.get_by_role("button",name="Add vehicle",exact=True).click()
                expect(page.locator("#hc-reports")).to_have_text("0")
                expect(page.locator("#hc-breaches")).to_have_text("—")
                go("/maintenance")
                expect(page.locator("#tasks article")).to_have_count(0)
                go("/reports")
                expect(page.locator("#report-content")).to_be_hidden()
                expect(page.locator("#export-report")).to_be_disabled()
                go("/alerts")
                expect(page.locator("#events article")).to_have_count(0)
                expect(page.locator("#vehicle-context")).to_contain_text("Second synthetic EV")
                go("/fleet")
                expect(page.locator("#fleet article")).to_have_count(2)
                expect(page.locator("#comparison tr")).to_have_count(2)
                page.locator("#task").select_option("active")
                expect(page.locator("#fleet article")).to_have_count(1)
                expect(page.locator("#fleet article")).to_contain_text("Synthetic acceptance EV")
                page.locator("#compare").select_option("coolant_temp_c")
                expect(page.locator("#comparison tr")).to_have_count(1)
                with page.expect_download() as fleet_download:
                    page.locator("#export").click()
                assert fleet_download.value.suggested_filename=="healthcar-local-fleet.json"
                snap("11-fleet")
                page.locator("#fleet article").get_by_role("button",name="Open overview").click()
                expect(page.locator("#hc-vehicle-name")).to_have_text("Synthetic acceptance EV")
                expect(page.locator("#hc-tasks")).to_have_text("1")
                go("/models")
                expect(page.locator("#registry article")).to_have_count(5)
                expect(page.locator("#active")).to_have_text("2")
                expect(page.locator("#archive")).to_have_text("3")
                page.locator("#filter").select_option("archive_only")
                expect(page.locator("#registry article")).to_have_count(3)
                page.locator("#filter").select_option("all")
                page.locator("#query").fill("PRONOSTIA")
                expect(page.locator("#registry article")).to_have_count(1)
                expect(page.locator('[data-component="motor"]')).to_be_visible()
                with page.expect_download() as registry_download:
                    page.locator("#export").click()
                assert registry_download.value.suggested_filename=="healthcar-model-registry.json"
                page.locator("#query").fill("")
                snap("08-model-center")
                page.locator('[data-component="battery"]').get_by_role("link",name="Open historical inference").click()
                expect(page).to_have_url(base+"/ml#battery-research")
                go("/ml")
                expect(page.locator("#submit")).to_be_enabled()
                page.locator("#example").click()
                page.locator("#confirm").check()
                page.locator("#submit").click()
                expect(page.locator("#result")).to_be_visible()
                expect(page.locator("#estimate")).to_contain_text("Ah")
                held_ml=[]
                page.route("**/api/ml/predict",lambda route:held_ml.append(route))
                page.locator("#submit").click()
                for _ in range(50):
                    if held_ml:break
                    page.wait_for_timeout(100)
                assert len(held_ml)==1
                page.locator("#v0").fill("1.82")
                held_ml[0].fulfill(status=200,content_type="application/json",body=json.dumps({"status":"available","estimate_ah":1.7,"persistence_ah":1.78}))
                page.unroute("**/api/ml/predict")
                expect(page.locator("#result")).to_be_hidden()
                expect(page.locator("#status")).to_contain_text("Inputs changed")
                expect(page.locator("#original-controls")).to_be_visible()
                page.locator("#original-run").click()
                expect(page.locator("#original-output")).to_contain_text("original model parity verified")
                expect(page.locator("#motor-controls")).to_be_visible()
                page.locator("#motor-run").click()
                expect(page.locator("#motor-output")).to_contain_text("original motor parity verified")
                expect(page.locator("#inverter-status")).to_contain_text("original fitted model unavailable")
                expect(page.locator("#inverter-controls")).to_be_hidden()
                expect(page.locator("#thermal-status")).to_contain_text("original fitted models unavailable")
                expect(page.locator("#thermal-rows tr")).to_have_count(4)
                expect(page.locator("#thermal-note")).to_contain_text("archived target-eligible predictions")
                expect(page.locator("#charging-status")).to_contain_text("original fitted models unavailable")
                expect(page.locator("#charging-rows tr")).to_have_count(4)
                expect(page.locator("#charging-current")).to_contain_text("usefulness gate not met")
                expect(page.locator("#charging-policy")).to_contain_text("Not a new network or physical fault test")
                snap("04-laboratory-ml")
                go("/replay")
                expect(page.locator("#body")).to_be_visible()
                page.locator("#component").select_option("charging")
                page.locator("#stream").select_option("charging_05")
                expect(page.locator("#metadata")).to_contain_text("not physical component failure")
                snap("05-replay")
                go("/live")
                page.locator("#sample").click()
                expect(page.locator("#count")).not_to_have_text("0 / 600 samples")
                expect(page.locator("#source")).to_contain_text("Illustrative")
                expect(page.locator("#status")).to_contain_text("Receiving measurements")
                snap("06-live")
                page.locator("#stop").click()
                expect(page.locator("#status")).to_have_text("Session deleted.")
                expect(page.locator("#monitor")).to_be_hidden()
                go("/account")
                expect(page.locator("#availability")).to_contain_text("dedicated cloud project")
                expect(page.locator("#auth")).to_be_hidden()
                # Responsive navigation on all module routes. No horizontal body overflow.
                for width in (390,768,1440):
                    page.set_viewport_size({"width":width,"height":900})
                    for route in ("/","/vehicle","/maintenance","/ml","/replay","/live","/account","/guide","/models","/reports","/alerts","/fleet"):
                        go(route)
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"),(width,route)
                    response=page.goto(base+"/cockpit")
                    assert response.status==200
                    expect(page.locator("#components button")).to_have_count(5)
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"),(width,"/cockpit")
                    if width==390:
                        snap("13-cockpit-mobile")
                    if width==390:
                        go("/")
                        expect(page.locator("#hc-nav-toggle")).to_be_visible()
                        expect(page.locator("#hc-navigation")).to_be_hidden()
                        page.locator("#hc-nav-toggle").click()
                        expect(page.locator("#hc-navigation")).to_be_visible()
                        page.locator("#hc-nav-toggle").click()
                        expect(page.locator("#hc-navigation")).to_be_hidden()
                        snap("07-mobile")
                go("/")
                page.once("dialog", lambda dialog: dialog.accept())
                page.locator("#clear-garage").click()
                expect(page.locator("#hc-reports")).to_have_text("—")
                assert not errors,errors
                ctx.close()
                browser.close()
                print("PRODUCT BROWSER ACCEPTANCE PASS: thirteen routes, three widths, isolated garage/report/task, lab inference, archived replay, temporary stream, cloud disabled")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)

if __name__=="__main__":
    run()
