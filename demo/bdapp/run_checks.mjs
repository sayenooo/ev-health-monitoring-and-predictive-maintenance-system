import { readFileSync } from "node:fs";
import { runDashboardTests } from "./dashboard_checks.mjs";
const html=readFileSync(new URL("./index.html",import.meta.url),"utf8");
const ledger=readFileSync(new URL("../../docs/BDAPP_MASTER_PLAN_CLOSURE_20261201.md",import.meta.url),"utf8");
const results=await runDashboardTests(html,ledger);
for(const name of results)console.log("PASS",name);
console.log(results.length+" dashboard checks passed (simulated DOM, not a browser).");
