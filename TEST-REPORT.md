# Quality assurance · Building Summary

## Result

PASS — all 30 answer paths (three answer classifications across each of ten exercises), three complete sessions, three viewport sizes, and a separate keyboard interaction test. No JavaScript page errors or horizontal overflow were observed during these sessions.

| Browser / viewport | Result |
|---|---|
| Chromium, 1366 × 768 | 10 correct submissions; full session and restart passed |
| Chromium, 390 × 844 | 10 contradiction submissions; full session and restart passed |
| Chromium, 320 × 700 | 10 unsupported submissions; full session and restart passed |
| Chromium, 1280 × 800 | Keyboard reveal, radio selection/navigation and submission passed |

## Assertions

- All ten topics and three guiding questions per exercise load.
- Passage and options are initially hidden; answers/evidence are not displayed prematurely.
- Passage stays available; guiding questions expand and collapse.
- Check answer is disabled before selection; one answer can be selected and changed.
- Shuffled option IDs are complete and unique, do not change after selecting, and remain paired with the correct displayed letters and explanations.
- Correctness is based on stable IDs, and the correct heading is identified on both incorrect branches.
- Every submission displays all three explanations, all WH evidence, and the three meaning mappings.
- Evidence phrases are highlighted in the passage without changing its text; submitted radios are locked.
- Back to passage works; no automatic advancement; next exercise clears the old state.
- All ten exercises can be completed; restart resets the session.
- No observed page errors or horizontal overflow in the tested feedback views.

## Visual review

Desktop reading and mobile feedback screenshots were inspected. The vertical layout, full-width passage, muted feedback colours, large reading text and evidence cards were retained.

## Limitations

The environment blocked both file and localhost navigation in Chromium. The tests therefore loaded the exact HTML contents with Playwright `set_content`; they exercised real browser rendering and JavaScript interactions, but not the hosting route itself. GitHub Pages deployment, real student hardware, Safari and Firefox were not verified. This is a tested first release, not a guarantee that every possible browser or future edit is free of defects. No formal screen-reader or accessibility audit was conducted. See the README for deployment instructions and the single content clarification made to the Tea exercise.
