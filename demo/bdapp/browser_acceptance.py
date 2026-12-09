"""Real Chromium acceptance for the offline BDAPP dashboard (no model inference)."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[2]
DASH = ROOT / "demo/bdapp"


def run(artifacts, executable=None, runtime_inventory=None):
    artifacts.mkdir(parents=True, exist_ok=True)
    report = (DASH / "verified_sparse_replay.json").read_bytes()
    assert json.loads(report)["totals"] == dict(records=15, available=11, unavailable=4, reviews=2, notifications=0)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=executable)
        context = browser.new_context(viewport={"width": 1440, "height": 1000}, offline=True)
        page = context.new_page()
        errors = []
        remote = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.on("request", lambda request: remote.append(request.url) if request.url.startswith(("http://", "https://")) else None)
        page.goto((DASH / "index.html").as_uri(), wait_until="load")
        expect(page.locator("#cards article")).to_have_count(10)
        expect(page.locator("#comparisons article")).to_have_count(10)
        expect(page.locator("#sample-count")).to_have_text("1 / 15")
        expect(page.locator("#sample")).to_contain_text("Unavailable — warmup")
        expect(page.locator("#replay-report tbody tr")).to_have_count(10)
        expect(page.locator("#replay-status")).to_contain_text("Bundled Python-verified")
        expect(page.locator("header .scope-label")).to_have_text("Linux archive scenario: engineering acceptance complete")
        expect(page.locator("#key-findings .defense-highlight strong")).to_have_text(["34.1%", "45.1%", "11.94%"])
        expect(page.locator("#companion-evidence .companion-stats strong")).to_have_text(["7,136", "560,329"])
        expect(page.locator("#acceptance")).to_contain_text("Global full G5/G6 acceptance remains false")
        final = page.locator("#final-run")
        expect(final.locator(".defense-highlight strong")).to_have_text(["96.83 s", "18/18", "5/5"])
        expect(final.locator("tbody tr")).to_have_count(4)
        expect(final.locator("tbody")).to_contain_text("404,488 results; 238 trials")
        expect(final.locator("tbody")).to_contain_text("155,841 results; 92 reported posts")
        expect(page.locator("#companion-evidence")).to_contain_text("Combined Charging A/B runtime records")
        final.locator("summary").click()
        expect(final.locator("details")).to_have_attribute("open", "")
        expect(final.locator("details")).to_contain_text("0211a3fe390df350a1ef592b8f5e67e115c8a7cd0bed38d719f6305b9adeca8b")
        expect(final.locator("details")).to_contain_text("not a second complete replay or new stage-failure recovery")
        expect(page.locator("#acceptance")).to_contain_text("current-revision full stage-failure recovery")
        final.scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "final-run-verification.png"))
        final.locator("summary").click()
        print("PASS: final recorded execution, distinct companion counts and scope")
        nav = page.get_by_role("navigation", name="Defense walkthrough")
        expect(nav.get_by_role("link")).to_have_count(6)
        for fragment in ("overview", "verified-source-summary", "research-evidence", "output-explorer", "warning-evidence", "acceptance"):
            expect(nav.locator(f'a[href="#{fragment}"]')).to_have_count(1)
            expect(page.locator(f"#{fragment}")).to_have_count(1)
        nav.get_by_role("link", name="03 Components").click()
        assert page.evaluate("location.hash") == "#research-evidence"
        page.locator("#overview").scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "desktop-overview.png"))
        print("PASS: defense navigation, key findings, companion counts and scoped acceptance")
        print("PASS: offline desktop initialization and verified report")

        def choose(group, label):
            button = page.locator(group).get_by_role("button", name=label, exact=True)
            button.focus()
            button.press("Enter")
            expect(button).to_have_attribute("aria-pressed", "true")
            expect(button).to_be_focused()

        for component in ["Battery", "Motor", "Inverter", "Thermal", "Charging"]:
            choose("#components", component)
            expect(page.locator("#cards article")).to_have_count(2)
            for module in ["Monitoring", "Prediction"]:
                choose("#modules", module)
                expect(page.locator("#cards article")).to_have_count(1)
            choose("#modules", "All")
        choose("#components", "Thermal")
        choose("#modules", "Prediction")
        expect(page.locator("#comparisons article")).to_have_count(3)
        expect(page.locator("#sample-count")).to_have_text("1 / 1")
        page.locator("#comparisons").scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "thermal-comparison.png"))
        choose("#components", "All")
        choose("#modules", "All")
        page.locator("#next").click()
        expect(page.locator("#sample-count")).to_have_text("2 / 15")
        expect(page.locator("#sample")).to_contain_text("391.2559")
        page.locator("#prev").click()
        expect(page.locator("#sample-count")).to_have_text("1 / 15")
        print("PASS: every component and module, keyboard focus, sample navigation")

        for _ in range(8):
            page.locator("#warning-step").click()
        expect(page.locator("#warning-demo .warning-row")).to_have_count(8)
        expect(page.locator("#warning-step")).to_be_disabled()
        expect(page.locator("#warning-demo .warning-row").last).to_contain_text("review closed")
        page.locator("#warning-reset").click()
        expect(page.locator("#warning-demo .warning-row")).to_have_count(0)
        print("PASS: explicitly synthetic warning lifecycle and reset")

        local = page.locator("#replay-file")
        local.set_input_files({"name": "verified.json", "mimeType": "application/json", "buffer": report})
        expect(page.locator("#replay-status")).to_contain_text("structure checked only")
        expect(page.locator("#replay-report tbody tr")).to_have_count(10)
        local.set_input_files({"name": "invalid.json", "mimeType": "application/json", "buffer": b"{bad"})
        expect(page.locator("#replay-status")).to_contain_text("Unavailable:")
        expect(page.locator("#replay-report tbody tr")).to_have_count(0)
        page.locator("#replay-reset").click()
        expect(page.locator("#replay-status")).to_contain_text("Bundled Python-verified")
        expect(page.locator("#replay-report tbody tr")).to_have_count(10)
        print("PASS: real file picker import, invalid report rejection, restore")

        if runtime_inventory is not None:
            inventory = runtime_inventory.read_bytes()
            summary = json.loads(inventory)
            local = page.locator("#file")
            local.set_input_files({
                "name": "runtime-inventory.json", "mimeType": "application/json", "buffer": inventory,
            })
            expect(page.locator("#status")).to_contain_text("Local counts loaded")
            rows = page.locator("#inventory tbody tr")
            expected = [
                " ".join(str(item[key]) for key in (
                    "component", "records", "available", "unavailable", "notifications",
                ))
                for item in summary["files"]
            ]
            assert len(expected) == 5
            expect(rows).to_have_text(expected, use_inner_text=True)
            unbound = dict(summary, runtime_streams_bound_to_original_runner=False)
            local.set_input_files({
                "name": "unbound-inventory.json", "mimeType": "application/json",
                "buffer": json.dumps(unbound).encode("utf-8"),
            })
            expect(page.locator("#status")).to_contain_text("Unavailable:")
            expect(rows).to_have_count(0)
            print("PASS: Python runtime inventory import, five component counts, unbound rejection")

        archive = page.locator("#verified-source-summary")
        expect(archive.locator("tbody tr")).to_have_count(18)
        expect(archive.locator(".stat strong")).to_have_text(
            ["10,957", "10,729", "228", "80", "4"]
        )
        archive.locator("summary").click()
        expect(archive.locator("details")).to_have_attribute("open", "")
        print("PASS: full archive source counts and expandable provenance")

        for width in (390, 320):
            page.set_viewport_size({"width": width, "height": 844})
            page.reload(wait_until="load")
            expect(page.locator("#cards article")).to_have_count(10)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"Horizontal overflow at {width}px"
            expect(page.locator("#final-run tbody tr")).to_have_count(4)
            archive = page.locator("#verified-source-summary")
            expect(archive.locator("tbody tr")).to_have_count(18)
            archive.scroll_into_view_if_needed()
            table_scroll = archive.locator(".scroll")
            table_scroll.evaluate("(node) => node.scrollLeft = node.scrollWidth")
            assert table_scroll.evaluate("(node) => node.scrollLeft > 0")
            page.screenshot(path=str(artifacts / f"mobile-{width}.png"))
        assert not errors, errors
        assert not remote, remote
        print("PASS: mobile widths 390/320, no page errors or external requests")
        context.close()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--executable", default=None)
    parser.add_argument("--runtime-inventory", type=Path, help="Python-produced bound summary.json to test locally")
    args = parser.parse_args()
    run(args.artifacts, args.executable, args.runtime_inventory)
