# Abdulquadri Odeshina · portfolio

Next.js (App Router) site built from the design canvas.

## Run it

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # production build
```

## How the pages are made

The designs live in `design/boards/*.dc.html` (exported from the Claude canvas).
`scripts/port_dc.py` turns each board into a React component in `components/boards/`:

| Route     | Board                  | Component                |
| --------- | ---------------------- | ------------------------ |
| `/`       | `HomeV17.dc.html`      | `HomeBoard.jsx`          |
| `/stack`  | `StackPage.dc.html`    | `StackBoard.jsx`         |
| `/quiz`   | `QuizPage.dc.html`     | `QuizBoard.jsx`          |
| `/resume` | `ResumePage.dc.html`   | `ResumeBoard.jsx`        |

After changing a board, run `npm run port` and rebuild. Don't edit the generated
`.jsx` files by hand: the next port overwrites them. Fixes that only apply to the
real site (link targets, the no-reflow rule for hiding the intro) are in the
script's `LINKS`, `LINKS_ALL` and `BUILD_CSS` tables.

## Still placeholder

Anything in `[square brackets]`: project names, metrics, side projects, the book,
email address, LinkedIn and X links, the resume PDF, and the quiz's research links.
