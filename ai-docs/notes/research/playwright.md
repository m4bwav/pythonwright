# Playwright for Python and Patchright: changes since mid-2025

Researched 2026-12-03 from primary sources only (GitHub releases, PyPI JSON, the upstream README).

## Current versions

| Library | Latest | Released | Python |
|---|---|---|---|
| playwright | 1.65.3 | 2026-12-01 | >=3.10; classifiers list 3.10 to 3.14 |
| patchright | 1.64.4 | 2026-11-02 | >=3.10 (trails upstream by about one minor) |

Sources: https://pypi.org/pypi/playwright/json, https://pypi.org/pypi/patchright/json

Python 3.9 is no longer supported (requires_python >=3.10). Python 3.13 and 3.14 are listed as supported.

## Playwright (ranked by how likely an agent hits it)

1. **`page.accessibility` removed**. Version 1.57.0, 2025-12-09. Agent writes `page.accessibility.snapshot()`. Correct: `expect(locator).to_match_aria_snapshot(...)` or `locator.aria_snapshot()`, or Axe for audits. Source: https://github.com/microsoft/playwright-python/releases/tag/v1.57.0
2. **`devtools=` launch option removed**. Version 1.58.0, 2026-01-30. Agent writes `chromium.launch(devtools=True)`. Correct: `chromium.launch(args=["--auto-open-devtools-for-tabs"])`. Source: https://github.com/microsoft/playwright-python/releases/tag/v1.58.0
3. **Bundled Chromium is now Chrome for Testing**. Version 1.57.0, 2025-12-09 (on arm64 Linux it is still Chromium). An agent assumes the open-source Chromium build, with its user agent and fingerprint. Screenshots, UA checks and bot detection can change, so do not hardcode Chromium-specific expectations. Source: v1.57.0 release above.
4. **`_react=` / `_vue=` selectors and the `:light` suffix removed**. Version 1.58.0. Agent writes `page.locator("_react=MyButton")` or `"div:light"`. Correct: `get_by_role`, `get_by_test_id` and plain CSS. Source: v1.58.0 release above.
5. **`handle=` option of `expose_binding()` removed**. Version 1.60.0, 2026-05-18. Agent writes `page.expose_binding("f", cb, handle=True)`. Correct: drop `handle` and pass plain values. In the same release `console_message.location()` line_number/column_number are deprecated in favor of `line`/`column`. Source: https://github.com/microsoft/playwright-python/releases/tag/v1.60.0
6. **`route.continue_()` ignores a `Cookie` header override**. Version 1.52.0, 2025-04-30. Agent writes `route.continue_(headers={..., "Cookie": "a=b"})`. Correct: `context.add_cookies([...])` before navigating. Source: https://github.com/microsoft/playwright-python/releases/tag/v1.52.0
7. **Elements inside hidden iframes count as hidden**. Version 1.64.0, 2026-10-13. An agent expects `is_visible()` to be True, or a click to work, inside an iframe styled `visibility:hidden`. Now `is_visible()` returns False, `to_be_visible` fails and actions wait. Make the frame visible first. Source: https://github.com/microsoft/playwright-python/releases/tag/v1.64.0
8. **Background pages and MV2 extensions gone**. Manifest v2 support was dropped in 1.55.0 (2025-08-28). In 1.56.0 (2025-11-11) the `backgroundpage` event is no longer emitted and `context.background_pages` returns `[]`. Agent writes `context.wait_for_event("backgroundpage")`. Correct: use an MV3 extension and `context.service_workers` / `context.wait_for_event("serviceworker")`. Sources: https://github.com/microsoft/playwright-python/releases/tag/v1.55.0, https://github.com/microsoft/playwright-python/releases/tag/v1.56.0

Platform note, not an API change: WebKit dropped macOS 13 (1.58) and macOS 14 (1.59, 2026-04-29). On an older Mac, pin an older Playwright or skip WebKit.

## Patchright

1. **Import path and installer**. Agent writes `from playwright.sync_api import ...` and runs `playwright install`. Correct: `from patchright.sync_api import sync_playwright` (or `patchright.async_api`) and run `patchright install chromium` / `patchright install chrome`. Source: https://github.com/Kaliiiiiiiiii-Vinyzu/patchright-python
2. **Only Chromium-based browsers are patched**. Agent uses `p.firefox` / `p.webkit` and expects stealth. Patchright does not support those browsers, so use `p.chromium`. Source: README above.
3. **Recommended stealth setup**. Agent writes `chromium.launch(headless=True, user_agent=...)` with custom headers. Correct: `p.chromium.launch_persistent_context(user_data_dir, channel="chrome", headless=False, no_viewport=True)` with no custom UA or headers. Source: README above.
4. **Console is disabled**. Agent writes `page.on("console", ...)` and gets nothing. Patchright turns off the Console API to avoid the Console.enable leak, so read state via `evaluate` instead. Source: README above.
5. **`evaluate` runs in an isolated context by default**. Agent's `page.evaluate("window.myAppGlobal")` returns undefined. Correct: `page.evaluate(expr, isolated_context=False)` to reach page globals. The same parameter exists on `evaluate_handle` and `evaluate_all`. Source: README above.
6. **Version lag**. Patchright 1.64.4 trails Playwright 1.65.3. Do not install both expecting matching browser builds, and pin `patchright==1.64.*` if a feature needs it. Sources: PyPI JSON above.
