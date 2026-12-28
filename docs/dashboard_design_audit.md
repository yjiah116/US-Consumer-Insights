# Impeccable dashboard design audit

## Research extension review

The historical and model-diagnostic additions retain the established typography, palette and page structure. The Impeccable alignment check examined 52 elements and 34 pairs and reported no findings. Desktop and emulated mobile screenshots were refreshed, and sampled keyboard navigation and focus outlines were checked. A low-opacity caption style was corrected; wide tables now have a named, keyboard-focusable scroll region and a mobile scroll instruction. These checks do not replace full screen-reader testing or testing on physical devices. The historical 13/20 design-health assessment is retained; no new score is claimed.

## Showcase documentation update

The requested colors, typography, layout, components, data visualization, accessibility and responsive sections were added to `DESIGN.md`, using the existing application and report styles. Doctor no longer reports missing design-section coverage. It suggests an optional compact map because the document exceeds its size threshold; the full public-facing file was retained so readers do not need an ignored local sidecar. The future Persuade/Experience build-path preference remains unset; it does not govern this Operate dashboard. The dashboard itself was not redesigned, and its existing screenshots remain representative. The 13/20 design-health assessment below remains unchanged.

## Final review after doctor

On 2026-12-28, `impeccable doctor --json` reported two informational findings and no automatic fixes. `DESIGN.md` contains design information in prose but lacks named colors, typography and components sections; the optional interactive `document` workflow can structure them. The optional `buildPath` choice is unset for future Persuade/Experience work; the present dashboard is an Operate surface and is code-led regardless. Neither finding prevents this application from running. No preference for future unrelated work was invented.

The running local overview returned HTTP 200. A direct detector run during initial loading reported a low-contrast label at 2.2:1. In a separate fully rendered Chrome session, the exact selector was absent and the detector returned `[]`; this narrows the issue to an unverified initial or transient state and does not certify every page. The static dashboard scan also returned `[]`. Native controls, semantic data tables, a visible focus style and previously captured desktop/mobile views remain present. Previously tested arrow-key navigation and sampled focus outlines were observed again in the local browser. No comprehensive screen-reader, full keyboard, physical touch or actual-device test is claimed.

The current assessment remains **13/20**: accessibility 3, performance 2, theming 2, responsive design 3 and implementation integrity 3. This is a limited design-health judgment, not a WCAG certification. The mobile overview requires scrolling before its first chart; available chart tables provide an alternative to hover-only values. No confirmed P0 or P1 issue was identified in the reviewed loaded state; the transient contrast warning and untested access modes remain limitations. See [portfolio_audit.md](portfolio_audit.md) for the release decision.

## Final refinement, 2026-12-28

The advanced view now states its principal insight and dynamically calculates the high-versus-low income standardized percentage-point contrast for M2 and M3. A visible keyboard focus style was added. In a local Chrome DevTools session, arrow keys moved the focused navigation radio from overview to spending and back, and a sample of Tab stops showed a 3 px solid computed focus outline, including the chart-data expander. This is a targeted keyboard interaction test, not complete keyboard coverage or a screen-reader test. Seven pages were recaptured in desktop and emulated 390 px mobile views. Impeccable's alignment measure reported zero findings across 11 elements on the loaded 1440×900 overview; its scope does not establish accessibility compliance. Physical touch and actual screen-reader testing were unavailable. Existing semantic chart tables remain available, although their real screen-reader behavior has not been independently tested.

Reviewed 2026-12-28 against the rendered local Streamlit app, current code, desktop and emulated 390 px mobile screenshots for all seven pages, automated application tests and the Impeccable detector. This is not an accessibility certification.

| Dimension | Score / 4 | Evidence and remaining limitations |
| --- | ---: | --- |
| Accessibility | 3 | Native labeled controls, consistent headings and semantic chart-data tables. The detector returned no findings on the fully loaded overview. Full screen-reader and keyboard coverage was not established. |
| Performance | 2 | The app reads aggregate tables rather than individual records. Formal performance and slow-device testing were not performed. |
| Theming | 2 | Consistent light palette. Some CSS and chart colors are hard-coded; dark mode was not validated. |
| Responsive design | 3 | Current desktop and emulated-mobile captures cover seven pages; chart labels and tables were revised after independent review. Physical-device and touch testing were not performed. |
| Implementation integrity | 3 | Navigation, sample bases and noncausal limits are visible. Current aggregate-only application tests passed. |
| **Total** | **13/20** | Further manual accessibility and device testing would improve confidence. |

The earlier detector warning identified a low-contrast label during a transient initial state. After typography and label-color changes, DevTools inspection of the fully loaded overview found no visible matching flagged label, and `impeccable detect` attached to that loaded page returned `[]`. This covers that state only and does not prove every label, page or interaction meets contrast requirements. The source line was increased to 14 px, headings use a consistent hierarchy, and semantic HTML data tables accompany charts.

An independent visual review identified compressed age labels on mobile, faint chart ticks and a low-contrast inline code token. The model comparison was changed to horizontal bars, axis tick colors and sizes were set explicitly, and inline code styling was darkened. A follow-up review confirmed that the age labels and inline code were readable; the final recaptured mobile overview chart also shows dark, separated tick labels. The six overview metrics still stack vertically on mobile, increasing scrolling; this is a low-severity usability tradeoff. All seven desktop and mobile viewport screenshots were recaptured following final application changes. Automated tests do not replace actual screen-reader, keyboard-only, physical-device or touch testing. The capture helper is Windows-specific. See [portfolio_audit.md](portfolio_audit.md) for the release assessment.
