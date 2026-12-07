# UI spec: Domino arrival-time study

## Audience and job

Readers are distributed-systems researchers, starting with the paper's authors. In one screen they should learn the question, what the paper's predictor does, what we measured on the released Azure trace and how close our reproduction came. Then they pick one datacenter pair, read its evidence for both predictors, compare it with a second pair and export the record.

## Direction

- Product: a reading copy of one study of Domino's request arrival-time prediction, with a pair-by-pair evidence log.
- Character: exact, ledger-like, unhurried.
- World: a network timing log. Each probe has a predicted arrival and an actual one, and it lands either before the deadline or after it. Paper-white sheet, graphite ink, one teal trace colour like an oscilloscope line.
- Moment: the measured chart, one dumbbell row per ordered pair, A (the paper's p95 predictor) in graphite and B (median plus pad) in teal.
- Signature: the deadline tick. A short vertical rule marks the predicted arrival. It is the heading mark of each section, the zero rule of the difference readout and the legend mark in the chart.

## Type pairing

Charter (system serif: Charter, Iowan Old Style, Georgia) for headings at weight 400 to 500; the system sans stack for body; ui-monospace (SF Mono, Menlo, Consolas) with tabular figures for every number and pair name. No web fonts are fetched.

## Palette with contrast

Declared in palette.json and checked by `python3 -m prt contrast`. Light: page #f6f5f1, surface #ffffff, primary text #1c1d1f, secondary #4a4d52, muted #5c6067, accent #3d9199 (lines and marks only), accent ink #0b5f5f for text, A ink #50555c, late ink #9b3527. Dark: page #141617, surface #1c1f21, primary #e8e6e1, secondary #bdbab2, muted #a29f96, accent #3fb6b6, late ink #e58a78. Hairlines are the primary text colour at 10% opacity. The accent is used for B only, so it always means "our predictor".

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Card padding 24, page edge 24 on phones and 48 on desktop. Space inside a group is smaller than between groups.

## Layout archetype

Arrival board split. First screen: left column holds the question, what the paper showed, our finding with its denominator and the control; right column holds the evidence log for one saved pair with the pair picker and the export. Below: the one measured chart, then the paper half and our half as separate sections, then disclosures for methods and limits, evidence and validation, and sources and licenses. At 200% and 250% text everything stacks to one column.

## Signature visualisation

Dumbbell chart of late rate per ordered pair on the evaluation hour, 30 rows sorted by B minus A. Each row: a graphite dot for A, a teal dot for B, a hairline between them. The selected pair row is outlined. Axis in percent, mono labels, muted grid. It sits in a focusable scroll region with a text summary and a table fallback.

## Control states

Buttons and selects at least 44px high, 1px hairline border, surface step on hover, 3px focus ring in the primary text colour with 2px offset, pressed state one surface step darker. Disabled is not used. Loading uses `aria-busy` on the status line; failure shows a plain sentence and a Retry button.

## Motion

One finite playback, started by the visitor: "Step through pairs" moves the selection down the 30 sorted rows at 700 ms a step and stops at the last row. Pause button, pauses on a hidden tab. Under reduced motion the play control is hidden and the full chart is already static. No other animation.

## Copy tone

Plain sentences with denominators. Headings name their own setting, for example "Reproduction on one hour of westus2 to francecentral". No exclamation marks, no hype, sentence case. Every number in the page text comes from claims.json; per-pair values in the evidence log are read at runtime from data.json, which build/project_data.py writes only from the validated results files that claims C1 to C9 cite.

## References used

1. Railway working timetables (printed arrival columns): informed the mono figure columns and the arrival board split.
2. Oscilloscope trace on graticule paper: informed the single teal trace colour and the muted grid.
3. Edward Tufte's dot-dash and dumbbell plots: informed one measured chart with two marks per row and no bars.
4. Unslop by Damir Sokolovsky (signs.md): informed the audit list, sentence-case labels and one accent used only for B.
5. The paper's own Table 3 layout: informed reporting A and B side by side per pair with the same columns.
