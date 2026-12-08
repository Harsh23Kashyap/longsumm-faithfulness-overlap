# Unslop review

Checklist: references/signs.md from unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens reviewed as images: phone at 250% text, desktop home, tablet at 200% text (3 screenshots from qa/screenshots).

## Direction
- Product: a study page about summary sentences whose "faithful" label was later revised.
- Character: exact, unhurried, a little bookish.
- World: an annotator's proof sheet, ink on paper, a yellow highlighter, a red proofreader's strike.
- Moment: the annotated sentence, with words shared with the source highlighted.
- Signature: the highlighter mark, used only on shared words.

## Signs found and fixed
- Type: the phone heading at 250% text overflowed the page ("summary" wider than the screen) because the small-screen rule sat before the main heading rule. Moved the rule last and set phone headings to 1.25rem. QA overflow and narrow-column checks now pass.
- Components: a bar label in the chart ran past the plot edge ("lower half, 35 of 652"). Narrowed the bar scale and removed the chart's minimum width so it scales with the column.
- Spacing: the fact list inside the two compare cards split into two cramped columns. The compare cards now stack label over value with one gap, and wrap to one column below 24rem.
- Loading: the status line stayed in the layout as a hidden-text block after load and was flagged as a narrow column. It is now removed from the layout once data loads; while loading it reserves the screen height, which took layout shift from 1 to under 0.05.

## Signs checked and absent
No gradients, glows, glass cards, gradient text, emoji, sparkle icons, pill badges, uppercase tracked labels, weight 800 or 900 headings, italic emphasis, hype words, exclamation marks, pulsing or bouncing motion, or parallax. One accent (highlighter #f2e400) appears only behind shared words and on the 404 page's single mark. The chart has two series, ink and grey, with no accent.

## Template look
The page does not use the grey page, Inter and one coloured button default: the neutrals are tinted toward paper and ink, the type is Charter with Gill Sans labels, and the first screen carries a real revised sentence rather than an empty box.

## Left as is
- Hyphenation breaks words in narrow body text at 200% and 250% (for example "chal-lenges"). It reads cleanly and prevents overflow, so it stays.
