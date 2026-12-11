# Building Summary · ESL Level 1

A complete, static, passage-based learning drill designed for Bangladeshi ESL learners. The original ten exercises are included. The application follows the approved `Building_Summary_Vertical_UIUX.pptx` and `Building_Summary_Master_Framework.docx`.

## Publish on GitHub Pages (no build required)

1. Create a new public GitHub repository called `building-summary` (or any name you prefer).
2. Extract the project ZIP. Upload **the contents** of the `building-summary` folder to the repository root. For the simplest setup, uploading `index.html` alone is sufficient. Keep the file name exactly `index.html`.
3. Commit the files to the `main` branch.
4. In your repository, open **Settings → Pages**. Under Build and deployment, choose **Deploy from a branch**. Select `main` and `/(root)`, then Save.
5. GitHub will show the published site URL when deployment succeeds. For a typical user-owned project repository, it has the form `https://YOUR-USERNAME.github.io/building-summary/`. Use the actual URL shown in Pages settings when sharing with students.

To update an existing drill, replace its `index.html` only if that repository is the intended Building Summary site. Do not overwrite an unrelated drill.

## Run locally

Open `index.html` in a browser with JavaScript enabled. If your browser blocks local HTML files, serve the directory instead:

```sh
python -m http.server 8000
```

Then visit `http://localhost:8000/` in your browser. No npm, API keys, backend, external fonts, or third-party scripts are needed. Inter is used when available on the device; otherwise the app uses a system sans-serif font. There is no account, timer, analytics or collection of student data. The current practice session is in memory; refreshing starts a new session.

## Student experience

1. Read the one-word topic and three guiding WH questions (no typed answers required).
2. Reveal the full-width passage. The original questions appear below it.
3. Reveal three shuffled headings. The passage stays above them, and the guiding questions collapse into an expandable row.
4. Select a heading; change the choice freely before checking. The check button is disabled until a choice is made.
5. Check the answer. Correct and incorrect submissions both reveal the correct heading, all three explanations, exact passage evidence, information categories and specific-to-general meaning transformations. Submitted answers are locked. The passage stays accessible, and feedback remains on the same page until the learner chooses to continue.
6. Advance through ten exercises; finish practice or start again.

The visual design uses the approved warm-white, charcoal and muted-green palette, rounded cards, a wide vertical reading surface, progressive disclosure, and restrained feedback colours. On narrow screens, the same hierarchy is maintained through vertical scrolling. Answer evaluation uses stable option IDs rather than display letters.

## Content and implementation notes

- The ten passages and guiding questions are from the supplied `Building_Summary_Drill.pdf`. All ten correct headings are retained.
- A single distractor was deliberately clarified: Tea's “The declining social importance of local tea stalls” is now “The lack of social importance of local tea stalls.” Present importance alone does not rule out declining importance over time, as the master framework itself notes (section 12). The new wording makes the intended contradiction explicit. The feedback was adjusted accordingly. The other exercise headings are unchanged.
- Exact contradiction evidence, unsupported-category descriptions, and passage-to-heading mappings are provided for each exercise. These are explanatory additions based on the supplied passages.
- Option data is embedded in the static page for offline use and simplicity. The interface conceals answers before submission, but this is a practice tool, not a secure exam: answers can be inspected in source code.
- There is no automatic advancement, login, score leaderboard or forced retry. Progress counts completed exercises rather than awarding scores.

## Repository structure

```text
building-summary/
├── index.html              # Complete application: HTML, CSS, data and JS
├── README.md               # Setup, deployment and maintenance guide
├── .nojekyll               # Serve files directly on GitHub Pages
├── TEST-REPORT.md          # Tests actually performed and limitations
└── tests/
    └── test_browser.py     # Reproducible Chromium UI regression tests
```

## Maintain or extend the content

Open `index.html`, locate `<script type="application/json" id="exercise-data">`, and edit the JSON array. Each exercise has a unique `id`, `topic`, `passage`, three `questions` with `key` and an array of exact `evidence` phrases, three `options` with unique IDs, classification (`correct`, `contradiction`, `unsupported`) and explanations, `correctId`, and `mappings` (source phrase, heading expression and transformation type). Keep evidence phrases verbatim in the passage. A contradiction needs actual textual evidence; a not-stated option needs an unsupported added category. Keep the count of choices at three. The counter automatically uses the number of exercises. The supplied regression tests intentionally require the original ten exercises and should be updated if the curriculum changes.

## Test the application

The student application has no dependencies. The optional developer tests use Python and Playwright:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/test_browser.py
```

If you have system Chromium, set `CHROMIUM_PATH` to its executable (the script also detects `chromium` on PATH). The tests inject the exact self-contained HTML into a real Chromium page without network navigation and use deterministic random sequences for repeatable shuffling checks. To save screenshots, set `SCREENSHOT_DIR` to an output directory before running the test. See `TEST-REPORT.md` for the verified coverage and remaining limitations.
