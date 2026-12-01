# UI spec: study-015 site

## Audience and job
A robotics researcher who knows learned dynamical systems, reading for about five minutes. The job: see that the paper writes one divergence term and the released code trains with another, see what that does to SEA on 12 LASA shapes, and check one shape's numbers.

## Visual direction from the research object
KoopMotion learns a flow field that carries a point from any start to the end of a handwritten LASA stroke. Its results are plotted as phase portraits: ink on paper, a goal dot, streamlines. The site is a plotter sheet: warm off-white paper, one dark green plotter ink for the paper's term, a grey pencil ink for the released code's term, and a hairline grid only inside the chart. No decoration outside the chart.

## Type pairing
Iowan Old Style (falls back to Palatino, then Georgia) for headings and text: a book face suits a reading page about a paper. ui-monospace for shape names (`leaf1`, `double_bended_line`) and figures, with tabular numerals. System fonts only, no downloads. Headings at weight 500, sizes 1.25 ratio from 1rem.

## Palette with contrast
Declared in palette.json, light and dark, 16 pairs, all at or above their WCAG minimum (lowest 4.8 for a control border, required 3.0). Accent #003c00 (dark plotter green) marks the paper's term and the one primary button; #8fd18f in dark mode. The code term uses neutral grey ink #5e6359, never a second hue, so the two variants differ by ink weight and the chart shows the accent only where the paper term sits.

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48. One card padding (16px). Sections 48px apart.

## Layout archetype
First screen, split: left column has the question, the finding with its denominator, the control and the inconclusive rule; right column has the goal ledger of one saved shape (leaf2) and one action ("Open the shape bench"). Then two labelled halves: "The paper" and "Our work". Then the shape bench full width: shape list, evidence card, compare picker, walk-through, the dumbbell chart, export. Then closed disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation
The goal ledger: for one shape, two rows on a fixed scale from minus 2 to 0 of mean div(F), the code term's dot near minus 2 (a contracting field) and the paper term's dot near 0, each with whether all 7 rollouts ended within 5 units of the goal. This is the mechanism in one picture. The one measured chart is a dumbbell of per-shape SEA, code then paper, on a log axis, 12 rows.

## Control states
Buttons and list items 44px tall, visible 3px focus ring, pressed state by `aria-pressed` with a filled accent background, disabled export never used. The shape list is a set of buttons; the compare picker is a `select`.

## Motion
One user-started walk-through steps the selected shape through the 12 shapes, 1.2 s per step, finite, pausable, stops when the tab is hidden. Under reduced motion the Play button is hidden and a note says to use the list. No other animation.

## Copy tone
Plain, specific, numbers with denominators. Every number shown comes from claims.json. Headings name their own setting ("Released code term vs paper term, 12 shapes, seed 0"; "Reproduction on Bended Line, code term, 3 seeds").

## References and the decision each informed
1. The paper's own phase-portrait figures (Fig. 3 of arXiv 2509.09074v2): ink-on-paper direction and the goal dot.
2. Engineering graph paper and pen plotters: hairline grid limited to the chart, one ink per variant.
3. Cleveland dot plots: the dumbbell over grouped bars for paired per-shape values on a log axis.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once or twice per screen, sentence-case labels, no glows or gradients.
