# The studio

This folder makes the pictures, the slide decks and the handbooks of the program. As a learner you do not need it.
Teachers can use it to change a drawing or a slide and to build everything again.

```bash
npm ci                                   # once
npx playwright install chromium          # once: the browser that draws the pictures
node build.js pictures 03                # diagrams (PNG), charts (PNG) and illustrations (JPEG) of module 3
node build.js pictures 03 idempotency    # only the pictures with this word in their name
node build.js decks 03                   # the PowerPoint file
node build.js handbooks 03               # lessons, labs and quiz as one PDF
node build.js all                        # everything (some minutes)
node books.js                            # the books that belong to no single module
```

| File | What it does |
|---|---|
| `content/NN.js` | What module NN shows: diagrams, charts, the illustration and the slides, written as short descriptions |
| `lib/sheet.js` | A diagram from a description. The same description becomes a PNG for the lesson and real shapes on a slide |
| `lib/chart.js` | Charts from real measurements. A PNG for the lesson, a chart that you can edit on the slide |
| `lib/scene.js` | Drawn people, shelves, servers and trucks for the illustrations |
| `lib/deck.js` | The kinds of slides: story, diagram, cards, compare, code, steps, numbers, quote, table |
| `lib/handbook.js` | Markdown to PDF with a cover, a table of contents and page numbers |

The tool tells you when a text does not fit into its box, when two labels lie on each other or when a slide has no notes for the speaker.

Fonts: Besley and Overpass (SIL Open Font License) in pictures and handbooks, Cambria and Calibri in PowerPoint. Icons: [Phosphor](https://phosphoricons.com) (MIT License).
