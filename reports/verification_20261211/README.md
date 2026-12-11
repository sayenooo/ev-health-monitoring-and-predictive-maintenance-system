# Verification evidence, 11 December 2026

Tested revision `2517bbcfcf86aa2703ffeeeeb0153993d126778c`, Linux, Python 3.12.16 and Chromium 143. Local documentation edits were present.

| Check | Evidence | Result |
|---|---|---|
| Python tests | [Log](pytest.log) | 1,132 passed, one warning |
| Dashboard logic | [Log](node.log) | 91 passed |
| Browser acceptance | [Log](browser.log) | 12 groups passed, using a Python-generated structural fixture |
| Final original-archive runner | [Final receipt](summary.json), [workflow](workflow/workflows.json), [log](final.log) | Passed, 147.43 seconds computational workflow |
| Source bridge | [Receipt](source_bridge/summary.json) | 18 pinned source hashes |
| Journal audit | [Receipt](journals/summary.json) | 22 histories, 10,957 records |

The workflow reproduced both NASA policy hashes and 560,329 Charging outputs. Rollback evidence is in the [battery](journals/battery/summary.json), [regular-grid](journals/regular_grid/summary.json) and [sparse](journals/sparse/summary.json) receipts. Their 8, 6 and 8 histories all record successful rollback exercises.

Receipt JSON files are retained byte-for-byte so the SHA-256 chain can be checked. Receipt references to generated SQLite and source files describe the original local execution. Those underlying private execution files are available in the original local run. Reproduce them with the five pinned archives and the [run guide](../../docs/BDAPP_FINAL_RUN_GUIDE_20261210.md).

Full G5, full G6 and independent EV validation remain false. The 147.43-second observation measures batch archive processing. This evidence applies to the named revision. Later product commits have separate checks.

## Data acquisition

[CALCE download manifest](calce_manifest.json) records six original archives, their source URLs, byte counts and SHA-256 values. [Excel inventory](excel_inventory.json) lists 152 XLSX files. Archive CRC checks passed. Capacity re-extraction remains pending. [Access checks](access.json) include the NASA HTTP 403 result.

The AITO follow-up was sent on 11 December. Eligible data remain pending. Original legacy `_009` trees were unavailable in the reviewed workspace and saved-file search. Their byte comparison remains unexecuted.

## Checks after updating to product revision 7890b85

The documentation branch was rebased onto `7890b85573ec6fdfd6e39f6bbf0e342e71f460b2`. The updated checkout passed [1,132 pytest tests](current-pytest.log), [55 product Python tests](current-product.log) and [73 JavaScript tests](current-js.log). Dashboard logic again passed 91 checks. The original-archive receipts above retain their `2517bbc` attribution.
