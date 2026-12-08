# UI spec: wrong "faithful" labels and word overlap

## Audience and job
A reader in NLP evaluation (the paper's authors, a reviewer, a student) who wants to know in two minutes what the paper did, what we reran from its released files, and what our added test found. The job of the page: show the question and the result with denominators, then let the reader open a real revised sentence, see which of its words appear in the source, compare it with a second case and export a note that a checker accepts.

## Direction
- Product: a study page about sentences in model summaries whose "faithful" label was later revised.
- Character: exact, unhurried, a little bookish.
- World: an annotator's proof sheet. Paper stock, black ink, a yellow highlighter run over words, a red proofreader's strike where a label was changed.
- Moment: the annotated sentence in the application, words highlighted where they occur in the source.
- Signature: the highlighter mark. It appears only on words shared with the source, never as decoration.

## Type pairing
Charter for headings and text (a reading face, matches the proof-sheet world), Gill Sans for labels and controls, Courier for figures and case ids. Headings at weight 400 to 500, sizes from a 1.25 scale: 0.875, 1, 1.25, 1.563, 2.441 rem. Sentence case everywhere, no tracked capitals. All three are system fonts on macOS with serif, sans and monospace fallbacks.

## Palette with contrast
From palette.json, checked with `prt contrast` (all pairs pass):
- Light: ink #1c1b17 on paper #f7f4ec 16.0; secondary #57534a; proof red #a3261b; raised card #fffdf7.
- Dark: text #ece7da on #191814; secondary #b0a996; proof red #ff8f7f; raised card #24221d.
- Accent: highlighter #f2e400, used only as a background behind ink text (13.0 in both themes). It is never used for text or lines on paper, where it would fail contrast.
- Chart: low overlap half in ink, high overlap half in a warm grey (#8a8478, 3.4 on paper, 4.8 on dark ink). One series pair, no accent in the chart.

## Spacing
4px grid. Page edge 24 (32 above 64rem), card padding 20, gap inside a group 8, between groups 32, between sections 48. Reading column max 42rem; the application widens to 64rem.

## Layout archetype
Proof sheet. A first screen with the question, the primary result with denominators, the control beside it, one saved revised sentence shown highlighted, and one action (open the case viewer). Below it the paper half (aim, method in plain terms, what we reproduced and how close), then our half (extension and result, the application, the one chart), then disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation
The annotated sentence: each word of a summary sentence is set in Charter; words that occur in the source document carry a highlighter mark; the original label is struck through in proof red with the revised label beside it. Overlap is the share of highlighted words. The source itself is not shown, so a reader sees the measure, not the licensed text.

## Control states
Selects and buttons in Gill Sans, 44px high, 1px border #6f6a5e, radius 4. Hover: raised surface step. Focus: 3px ink outline offset 2. Disabled: secondary text, no border change. Pressed: 1px inset.

## Motion
One user-started, finite walk through the saved cases (Play steps through the low overlap cases once, about 1.2 s each, Pause stops it, it stops on hidden tabs). Under reduced motion the Play button is hidden and the viewer shows the case directly. No load animation.

## Copy tone
Plain, specific, numbers with denominators, limitations beside the claim they limit. Every number comes from claims.json or from the projected case table checked by build/check_projection.py.

## References and the decision each informed
1. Proofreading marks (the BS 5261 strike and margin convention): the struck original label with the revised one beside it.
2. Printed concordance and highlighter study notes: highlight only words shared with the source.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): quiet chrome, one accent used in one place, sentence case labels, one chart with two series.
4. The paper's own Table 2 and Figure 3 layout: the reproduction is reported as a small table of counts, not a chart.
