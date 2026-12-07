# Unslop review

Method: Unslop by Damir Sokolovsky (references/signs.md, commit 620163e), CC BY 4.0. Screens judged: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png from the first passing QA run (3 screenshots opened).

## Audit against signs.md

- Surfaces and color: one neutral paper ramp, no gradients, glows, blobs or neon borders. The teal accent marks only B and the deadline tick. No change needed.
- Type: headings at weight 500 in Charter, sentence case, no tracked uppercase labels, numbers in one mono tabular format. No change needed.
- Icons: none, no emoji. No change needed.
- Spacing: 4px steps throughout. No change needed.
- Copy: headings name their setting, no exclamation marks or hype words, labels without trailing periods. Found: automatic hyphen breaks ("re-quest", "predic-tor") in running copy on desktop. Fixed by setting hyphens to manual.
- Components: found the pair pickers truncating pair names ("westus2 to francecent") on desktop. Fixed by stacking the two pickers in one column. One chart with two series and one outline for the selected row; no stat-card sparklines.
- Landing and hero: one primary action (Export this record) next to the evidence; no badges or social proof.
- Visuals: the chart is the only visual.
- Motion: one user-started, finite step-through; hidden under reduced motion.

## Enlarged text

- Tablet at 200%: one column, the evidence table scrolls inside its named region, copy reads in order.
- Phone at 250%: one column, no page overflow, no squeezed text (QA checks pass). Lines are short at this size, as expected.

## After the fixes

Rebuilt and reran the full QA: 40 passed, 0 failed. registry-check then flagged the first accent (#158c8c) as CIEDE2000 14.9 from an earlier site, so the accent became #3d9199, was claimed again, and QA ran once more: 40 passed, 0 failed. The fixed screens were not reopened as images, to stay within 3 screenshots.
