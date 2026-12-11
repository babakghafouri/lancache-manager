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
