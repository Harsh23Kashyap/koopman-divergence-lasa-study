# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots looked at as images: qa/screenshots/desktop-home.png (after QA run 2), qa/screenshots/tablet-text-200.png was not opened, qa/screenshots/phone-text-250.png (after QA run 3; at 390 by 29859 pixels it displays too small to read, so the 250% text result rests on the QA checks for overflow and squeezed text, which passed).

## Found and fixed
- Shape names broke mid-word: `double_bended_line` wrapped as `double_bended_lin` / `e` in the shape list and was hyphenated in the chart row. Fixed with a wider list column, `overflow-wrap: break-word` instead of `anywhere`, and `hyphens: manual` on monospace names.
- QA run 1 failures, fixed before run 2: shape buttons overflowed the phone at 250% text, the leaf2 card heading was squeezed below 4 characters per line at 250%, and layout shift (CLS 0.204 mobile, 0.131 desktop) from the footer moving when results loaded. Fixed with shrinkable flex bases, smaller card padding and heading, and `min-height: 100vh` on main.
- QA run 2 failure, fixed before run 3: the h1 word "divergence" ran past a 390 px phone at 250% text; the h1 minimum size dropped to 1.5rem.

## Checked and not present
- Surfaces and color: no gradients, glows, blobs or glass. One accent (#003c00) used for the paper term marks, the selected shape and the two primary actions; grey pencil ink for the code term.
- Type: headings at weight 500, sentence case, no uppercase tracked labels, tabular monospace figures in one format.
- Icons: none, no emoji.
- Copy: no greeting, no exclamation marks, no hype words; buttons without trailing periods.
- Components: one chart, two series, muted grid; no badges or pills.
- Motion: one user-started, finite walk-through; nothing animates on load or scroll.

## Left as is
- The "Saved results loaded" status line stays visible at the top; it is the live region that announces loading and errors.
