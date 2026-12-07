# Unslop review

Checklist: the signs list from unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots reviewed as images: qa/screenshots/desktop-home.png, and two crops of qa/screenshots/phone-text-250.png (the 250% text phone view). That is 3 of the 3 allowed. tablet-text-200.png was not opened; its QA checks for overflow and squeezed text pass.

## Audit (first QA pass, before fixes)

- Surfaces and color: no gradients, glows, blobs or glass. One neutral paper ground and white surfaces with hairlines. Sign found: the accent green sat on the finding's left rule as well as on the q = 1 row, the primary button, the mean dot and the pressed seed, so it meant two things.
- Type: headings at weight 400, sentence case, no tracked uppercase labels, tabular mono figures. Sign found at 250% text on a phone: the 1.5rem section heading and the h1 pushed single words ("weighting", "reproduction:") past the column, which made the page scroll sideways (QA: page width 466 and then 446 against a 390 viewport).
- Icons: none used. No emoji.
- Spacing: 4px steps; section gaps 48px. Sign found: 1.5rem page padding plus 1.5rem bench padding left about 150px of text width at 250% on a phone, so the seed title and evidence rows were squeezed (QA flagged h3, h4 and dd).
- Copy: no greetings, exclamation marks or hype. Sign found: our extension claims sat under a heading that named only the reproduction ("Our reproduction: ..."), so a claim about the 5 held-out seeds read as if it were about the development seed.
- Components: one chart (the per-seed gap), one series plus its mean; muted grid. Sign found: the gap chart scaled up past its design width on desktop, so its axis labels grew to about twice the body size.
- Landing and hero: question as the headline, one action, a real product view (the device ruler for data seed 1) beside it. Sign found: the hero ruler's labels rendered at about 9px after scaling down.
- Visuals and motion: one visual per section at most. The only motion is a user-started, finite step through 5 seeds; it is hidden under reduced motion.

## Fixes applied

- The finding's rule is now ink; the accent marks only q = 1 ticks and band, the mean and its interval, the pressed seed and the primary action.
- Under 40rem: page padding 1rem, h1 1.375rem, h2 1.1875rem, h3 and h4 1.0625rem, headings may break inside a word, bench and figure padding 0.75rem.
- The right half is now "Our work: NumPy q-FedAvg on regenerated Synthetic data, 2,000 rounds", with "Reproduction on the development seed" and "Extension on 5 held-out data seeds" as its own subheadings.
- Gap chart capped at 48rem wide with a 480px minimum inside its scroll region; SVG labels raised to 14px.

## Result

The last QA run in qa/qa-report.json passes every check. It ran after these fixes; earlier failing reports are in qa/history/.
