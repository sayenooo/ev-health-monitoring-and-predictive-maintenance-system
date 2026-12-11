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
        expect(page.locator("#component-insights .insight-stat strong")).to_have_text(["10,957", "10,729", "228", "80"])
        expect(page.locator("#sample-visual")).to_contain_text("Unavailable — warmup")
        expect(page.locator("#sample-visual svg")).to_have_count(0)

        expect(page.locator("#replay-report tbody tr")).to_have_count(10)
        expect(page.locator("#replay-status")).to_contain_text("Bundled Python-verified")
        expect(page.locator("header .scope-label")).to_have_text("Linux archive scenario: PASS_SCOPED")
        expect(page.locator("#key-findings .defense-highlight strong")).to_have_text(["34.1%", "45.1%", "11.94%"])
        expect(page.locator("#companion-evidence .companion-stats strong")).to_have_text(["7,136", "560,329"])
        expect(page.locator("#acceptance")).to_contain_text("Global full G5/G6 acceptance remains false")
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
        shortcuts = page.locator(".vehicle-choices")
        expect(shortcuts.get_by_role("button")).to_have_count(6)
        expect(shortcuts.get_by_role("button", name="All", exact=True)).to_have_attribute("aria-pressed", "true")
        for name in ["Battery", "Motor", "Inverter", "Thermal", "Charging"]:
            shortcuts.get_by_role("button", name=name, exact=True).click()
            expect(shortcuts.get_by_role("button", name=name, exact=True)).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#cards article")).to_have_count(2)
            expect(page.locator(f'.vehicle-svg [data-part="{name}"]')).to_have_class("selected-part")
            expect(page.locator("#components").get_by_role("button", name=name, exact=True)).to_be_focused()
        shortcuts.get_by_role("button", name="All", exact=True).click()
        expect(page.locator("#cards article")).to_have_count(10)
        expect(page.locator(".vehicle-svg .selected-part")).to_have_count(0)
        expect(page.locator("#final-run-evidence")).to_contain_text("105.18 s")
        expect(page.locator("#battery-validation")).to_contain_text("63.33%")
        print("PASS: interactive vehicle domain shortcuts, final replay and v14 evidence")
        model = page.locator("#ev-model")
        expect(model.locator("[data-part]")).to_have_count(5)
        original_geometry = model.locator('[data-part="Battery"] polygon').first.get_attribute("points")
        page.locator("#ev-angle").fill("95")
        expect(page.locator("#ev-angle-value")).to_have_text("95°")
        assert model.locator('[data-part="Battery"] polygon').first.get_attribute("points") != original_geometry
        page.locator("#ev-tilt").fill("80")
        expect(page.locator("#ev-tilt-value")).to_have_text("80°")
        for rotation in ["-180", "-90", "0", "90", "180"]:
            page.locator("#ev-angle").fill(rotation)
            assert model.evaluate("""svg => [...svg.querySelectorAll("polygon,polyline")].every(p=>{
              const b=p.getBBox();return b.x>=0&&b.y>=0&&b.x+b.width<=540&&b.y+b.height<=320;
            })"""), "projected EV geometry outside viewport"
        page.locator("#ev-shell").click()
        expect(model.locator(".ev-outline")).to_have_count(0)
        page.locator("#ev-reset").click()
        expect(page.locator("#ev-angle-value")).to_have_text("35°")
        expect(page.locator("#ev-tilt-value")).to_have_text("34°")
        expect(page.locator("#ev-shell")).to_have_attribute("aria-pressed", "true")
        expect(model.locator(".ev-outline")).to_have_count(6)
        assert model.locator('[data-part="Battery"] polygon').first.get_attribute("points") == original_geometry
        shortcuts.get_by_role("button", name="Battery", exact=True).click()
        page.locator("#ev-angle").fill("-45")
        expect(model.locator('[data-part="Battery"]')).to_have_class("selected-part")
        expect(page.locator("#ev-selection")).to_contain_text("voltage monitoring")
        page.locator("#ev-reset").click()
        shortcuts.get_by_role("button", name="All", exact=True).click()
        page.locator("#overview").scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "ev-cutaway.png"))
        print("PASS: 3D geometry rotation, tilt, viewport, shell, selection persistence and reset")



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
        expect(page.locator("#component-insights h3")).to_have_text("Thermal analytics")
        expect(page.locator("#component-insights .insight-stat strong")).to_have_text(["1,624", "1,454", "170", "44"])
        expect(page.locator("#component-insights .coverage-row")).to_have_count(3)
        expect(page.locator("#component-insights .coverage-row strong")).to_have_text(["89.12%", "89.34%", "91.88%"])
        expect(page.locator("#component-insights .horizon-table tbody tr")).to_have_count(3)
        expect(page.locator("#sample-visual svg")).to_have_count(1)
        expect(page.locator("#sample-visual")).to_contain_text("14.06783")
        expect(page.locator("#sample-visual")).to_contain_text("13.25282")
        expect(page.locator("#sample-visual")).to_contain_text("14.88283")
        expect(page.locator("#sample-visual")).to_contain_text("not the future target")
        page.locator("#component-insights").scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "thermal-analytics.png"))
        choose("#components", "Battery")
        expect(page.locator("#component-insights .insight-stat strong")).to_have_text(["555", "547", "8", "20"])
        expect(page.locator("#component-insights .coverage-row strong")).to_have_text(["87.75%", "80.20%", "80.21%"])
        expect(page.locator("#component-insights .horizon-table")).to_contain_text("Drift")
        choose("#components", "Charging")
        expect(page.locator("#component-insights .coverage-row")).to_have_count(0)
        expect(page.locator("#component-insights")).to_contain_text("Not zero coverage")
        expect(page.locator("#sample-visual")).to_contain_text("No interval supplied")
        choose("#components", "Thermal")
        print("PASS: component inventory, task-filtered coverage, horizon comparisons and original uncertainty visualization")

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
        history = page.locator("#event-history")
        expect(history.locator(".event-card")).to_have_count(15)
        expect(history.locator(".event-group")).to_have_count(10)
        expect(page.locator("#notification-center .nc-summary strong")).to_have_text(["80", "4", "228"])
        page.locator("#event-status").select_option("review")
        expect(history.locator(".event-card")).to_have_count(2)
        expect(history.locator(".event-tag")).to_have_text(["Review flagged", "Review flagged"])
        page.locator("#event-component").select_option("Inverter")
        expect(history.locator(".event-card")).to_have_count(1)
        history.get_by_role("button", name="Inspect original output").click()
        expect(page.locator("#components").get_by_role("button", name="Inverter", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#modules").get_by_role("button", name="Monitoring", exact=True)).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#sample")).to_contain_text("NASA_IGBT_Device2")
        expect(page.locator("#output-explorer h2")).to_be_focused()
        page.locator("#event-reset").click()
        expect(history.locator(".event-card")).to_have_count(15)
        page.locator("#event-status").select_option("notification")
        expect(history.locator(".event-card")).to_have_count(0)
        expect(history).to_contain_text("four original archive notifications")
        page.locator("#event-status").select_option("unavailable")
        expect(history.locator(".event-card")).to_have_count(4)
        page.locator("#event-reset").click()
        page.locator("#event-query").fill("CUP5")
        expect(history.locator(".event-card")).to_have_count(3)
        page.locator("#event-query").fill("does-not-exist")
        expect(history).to_contain_text("No representative events match")
        page.locator("#event-reset").click()
        expect(history.locator(".event-card")).to_have_count(15)
        page.locator("#event-status").select_option("review")
        page.locator("#notification-center").scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "notification-center.png"))
        page.locator("#event-reset").click()
        choose("#components", "All")
        choose("#modules", "All")
        print("PASS: source-grouped history, status and domain filters, empty states, search and original output navigation")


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

        external = page.locator("#external-validation-status")
        expect(external).to_contain_text("63.33 / 62.50 / 66.67%")
        expect(external).to_contain_text("7.22%")
        expect(external).to_contain_text("35,372")
        expect(external).to_contain_text("Independent scientific acceptance: OPEN")
        expect(external).to_contain_text("no new eligible external dataset")
        print("PASS: external validation status retains development and retrospective scope")

        center = page.locator("#research-center")
        studies = center.locator("#study-rows tr")
        expect(studies).to_have_count(10)
        expect(center.locator("#study-count")).to_have_text("10 of 10 studies")
        expect(studies.filter(has_text="Battery A")).to_contain_text("all below 70%")
        page.locator("#study-domain").select_option("Thermal")
        expect(center.locator("#study-count")).to_have_text("2 of 10 studies")
        page.locator("#study-branch").select_option("B")
        expect(center.locator("#study-count")).to_have_text("1 of 10 studies")
        expect(center.locator("#study-rows tr:visible")).to_contain_text("34.1%")
        page.locator("#study-disposition").select_option("reference")
        expect(center.locator("#study-empty")).to_be_visible()
        expect(center.locator("#study-count")).to_have_text("0 of 10 studies")
        page.locator("#study-reset").click()
        expect(center.locator("#study-rows tr:visible")).to_have_count(10)
        expect(center.locator("#study-empty")).to_be_hidden()
        page.locator("#study-disposition").select_option("below")
        expect(center.locator("#study-rows tr:visible")).to_have_count(3)
        page.locator("#study-reset").click()
        expect(center.locator("#literature-rows tr")).to_have_count(17)
        for domain, count in [("B", 5), ("M", 3), ("I", 3), ("T", 4), ("C", 2)]:
            page.locator("#literature-domain").select_option(domain)
            expect(center.locator("#literature-rows tr:visible")).to_have_count(count)
            expect(center.locator("#literature-count")).to_have_text(f"{count} of 17 evidence records")
        page.locator("#literature-domain").select_option("all")
        expect(center.locator("#literature-rows tr:visible")).to_have_count(17)
        expect(center).to_contain_text("not an exhaustive systematic review")
        expect(center).to_contain_text("23 descriptive retained records")
        expect(center).to_contain_text("14 unresolved")
        expect(center.get_by_role("link", name="Consolidated 11 December evidence map")).to_have_attribute("href", "../../reports/f08_prisma_literature_20261210/CONSOLIDATED_REVIEW_20261211.md")
        expect(studies.filter(has_text="Charging B")).to_contain_text("92 known charging posts")
        center.scroll_into_view_if_needed()
        page.screenshot(path=str(artifacts / "research-center.png"))
        print("PASS: ten-study registry, finding and branch filters, empty/reset states and 17-source evidence map")


        for width in (390, 320):
            page.set_viewport_size({"width": width, "height": 844})
            page.reload(wait_until="load")
            expect(page.locator("#cards article")).to_have_count(10)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"), f"Horizontal overflow at {width}px"
            archive = page.locator("#verified-source-summary")
            expect(archive.locator("tbody tr")).to_have_count(18)
            archive.scroll_into_view_if_needed()
            table_scroll = archive.locator(".scroll")
            table_scroll.evaluate("(node) => node.scrollLeft = node.scrollWidth")
            assert table_scroll.evaluate("(node) => node.scrollLeft > 0")
            page.screenshot(path=str(artifacts / f"mobile-{width}.png"))

        # New standalone viewer: a structural fixture deliberately uses
        # fabricated journal hashes, not a claim of source-backed execution.
        page.goto((DASH / "journal.html").as_uri(), wait_until="load")
        expect(page.locator("#status")).to_contain_text("No local receipt loaded")
        expect(page.locator("#result")).to_be_hidden()
        fixture = page.evaluate("""() => {
          const fake = "a".repeat(64);
          return {schema_version:"healthcar.unified_journal_audit.v1", status:"passed",
            do_not_consume:false, full_g6_acceptance:false, independent_ev_validation:false,
            source_streams:18,journals:22,source_receipt_sha256:fake,reference_sha256:fake,
            source_hashes:design.refs,totals:globalExpected,components:design.comp,
            stages:{battery:{journals:8,records:555,receipt_sha256:fake},
              regular_grid:{journals:6,records:2654,receipt_sha256:fake},
              sparse:{journals:8,records:7748,receipt_sha256:fake}},
            journal_inventory:design.expected.map(e=>({...e,records:design.counts[e.source]/
              (e.source==="thermal"?4:e.source==="charging"?2:1),journal_sha256:fake}))};
        }""")
        picker = page.locator("#journal-file")
        def upload(value):
            picker.set_input_files({"name":"synthetic-structure-test.json","mimeType":"application/json",
                                    "buffer":json.dumps(value).encode("utf-8")})
        upload(fixture)
        expect(page.locator("#status")).to_contain_text("checked only")
        expect(page.locator("#result")).to_be_visible()
        expect(page.locator("#component-rows tr")).to_have_count(5)
        expect(page.locator("#journal-rows tr")).to_have_count(22)
        expect(page.locator("#totals strong")).to_have_text(["10,957","228","80","4"])
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")
        page.screenshot(path=str(artifacts / "journal-structural-fixture-mobile.png"))
        invalid = dict(fixture, journal_inventory=fixture["journal_inventory"][:-1])
        upload(invalid)
        expect(page.locator("#status")).to_contain_text("Unavailable:")
        expect(page.locator("#result")).to_be_hidden()
        expect(page.locator("#journal-rows tr")).to_have_count(0)
        upload(fixture)
        expect(page.locator("#result")).to_be_visible()
        page.locator("#journal-reset").click()
        expect(page.locator("#result")).to_be_hidden()
        expect(page.locator("#status")).to_contain_text("No local receipt loaded")
        print("PASS: unified journal viewer, local structural fixture, invalid inventory, reset and mobile overflow")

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
