# 04 — Responsive
<!-- Injected: S4, after layout exists (breakpoint rules are unactionable before). Distilled from: ui-styling, webapp-testing findings, apple-design touch rules. -->

Breakpoints: 390 mobile, 768 tablet, 1440 desktop.

1. Nothing scrolls horizontally at any width. Check this first; it is the most common failure.
2. Tap targets minimum 44x44px on mobile.
3. Multi-column layouts stack to one column below 768.
4. Hero headline scales to roughly 60% of desktop size at 390, never below 28px.
5. Section vertical padding halves on mobile, no more.
6. Navigation collapses to one menu button below 768, keeping one visible CTA.
7. Images never exceed 100% of their container.
8. Sticky header never covers more than 15% of mobile viewport height.
9. Check every section at 390 before reporting done.
