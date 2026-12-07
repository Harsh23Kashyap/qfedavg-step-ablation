# UI spec: q-FedAvg step-length study

## Audience and job

A federated learning researcher (first of all the paper's senior author) who wants to see in under a minute what we asked, what the paper showed, what we reproduced and how far it got, and then check our result on one data seed by looking at the devices themselves. The page is a working note, not a pitch.

## Visual direction from the research object

The object is a roll call of client devices. Each device ends training with one test accuracy, and q-FFL is about how spread out those accuracies are. So the page is a device roll-call sheet: a ruled sheet where every device is one tick on a 0 to 100% accuracy rule, one row per training arm. Spread is something you see as a wide or narrow row of ticks. Everything else on the page is quiet paper and ink.

## Type pairing

- Headings: Rockwell, then a slab fallback (`Rockwell, "Roboto Slab", "DejaVu Serif", Georgia, serif`), weight 400 and 500. A slab reads like a stencilled lab label and suits a roll call.
- Text and controls: Gill Sans (`"Gill Sans", "Gill Sans MT", "Trebuchet MS", system-ui, sans-serif`), 17px base, line height 1.55.
- Figures and device ids: Menlo (`Menlo, "SF Mono", Consolas, monospace`) with tabular figures.
- All system stacks; no web font download.

## Palette with contrast (checked by `prt contrast`)

| Role | Light | Dark | Contrast |
|---|---|---|---|
| Page | #f7f5ef | #141611 | |
| Surface | #ffffff | #1d2019 | |
| Ink | #1c1f1a | #ecebe4 | 15.4 light on page, 13.8 dark on surface |
| Muted ink | #55594f | #b3b5aa | 6.9 light, 7.9 dark |
| Accent (q = 1 ticks only) | #1e9c00 | #45c22a | 3.3 light (ui), 7.1 dark |
| Accent ink (links, accent text) | #1d6a06 | #86dd6c | above 4.5 on both surfaces |
| q = 0 ticks | #6f7268 | #a3a69b | above 3.0 |
| step_only ticks | #8a5a12 | #d9a65a | above 3.0 |

The accent appears only on the q = 1 row, the primary button and links. The q = 0 row is grey ink, step_only is ochre.

## Spacing

4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48, group gap 16, row gap 8. Controls at least 44px tall.

## Layout archetype

Device roll-call split. First screen: left column holds the question, the paper's result, our finding with its denominator, the q = 1 control and one action; right column holds the saved example (data seed 1 as a three-row device ruler). Below, the paper half and our half sit side by side under headings that name their own setting. Then one seed bench (the application view) and one measured chart. Then closed disclosures for methods, limits, checks, sources and licenses. Single column under 860px.

## Signature visualisation

Three-row device ruler in SVG. Each row is one arm (q = 0, step_only, q = 1); each device is one 2px tick on a shared 0 to 100% axis; a band under each row spans the mean plus and minus one standard deviation. A selected device is drawn taller in ink across all three rows so its movement between arms reads at once.

## The one measured chart

Per-seed gap D = variance(step_only) minus variance(q = 1), one dot per data seed on a horizontal axis from 0, with the mean and its 95% interval drawn as a line. Muted grid, mono labels, accent only on the mean.

## Control states

Buttons and the seed list: default (hairline border), hover (surface step), focus (2px accent-ink outline offset 2px), pressed (`aria-pressed="true"`, filled accent ink with page text), disabled (muted, no pointer). Select menus use the native control. Loading shows a status line with `aria-busy`; failure shows a plain sentence and a Retry button.

## Motion

Only one motion: a user-started step through the 5 data seeds, one second each, finite, pausable, paused when the tab is hidden. Under reduced motion the Play control is hidden and the bench is fully static. No hover scaling, no load-in animation.

## Copy tone

Plain, specific, sentence case. Every number has its denominator or setting. No exclamation marks, no hype words, no em or en dashes. Claims sit under a heading that names the condition they describe.

## References used

1. Edward Tufte's strip plots (rug plots) in The Visual Display of Quantitative Information: one tick per observation decided the device ruler instead of a histogram.
2. The paper's own Figure 2 (accuracy distributions of q = 0 against q > 0): decided that the spread, not the mean, is the visual subject.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent used on one row, sentence-case labels, hairline borders and no glow.
4. Lab notebook and roll-call sheets with ruled lines: decided the paper ground, the slab headings and the hairline rules.
