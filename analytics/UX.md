# XCache NOC UX
Reference: https://github.com/SecOps-7/MikroDash/tree/a9665138a0410cd45647613e7d55530097c4f0df
Reviewed DESIGN.md, web/public/app.css, web/public/css/dashboard-grid.css and web/src/pages/dashboard.ts.
Implementation is independent React, not a port of the MikroDash Go/TypeScript application.
- Near-black field, subtle blue/green glows, dense bordered cards, cyan controls, green HIT, cyan upstream, violet other.
- Vazirmatn for Persian, local JetBrains Mono for technical values; no CDN.
- Right-side collapsible navigation for RTL, mobile navigation grid, keyboard focus, scroll-contained tables.
- Responsive overview grid; no drag/resize editor or palette picker yet.
- Live stream uses existing reconnect behavior; no fake connection status.
- Existing manager is untouched. Separate analytics login, port and data volumes.

## Apps Usage parity pass
Default page is the light LTR MikroDash Apps Usage layout: compact top bar, four metrics, orbit ring, service tiles, actual per-service sparklines, sortable table, category/search controls, detail dialog and persisted theme. Original Persian pages remain accessible from the XCacheDash / LanCache menu. Router Rx/Tx is deliberately replaced by measured HTTP HIT/MISS+; no router rule management or synthetic data. Category client counts are not added across services. Source: MikroDash page-apps.html, apps.ts, app.css, DESIGN.md at a9665138a0410cd45647613e7d55530097c4f0df. CI runs a Chromium smoke test with real fixture traffic and uploads light/dark/mobile screenshots.
