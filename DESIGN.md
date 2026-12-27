# Design System — publicfigures.com.au (Public Figures)

> **Hierarchy:** Inherits universal UX, table, chart, menu, and anti-slop rules from global `pete-taste.md`. This file owns the **`publicfigures.com.au`-specific** visual system ("Antipodean Almanac" — `src/styles/almanac.css`, `src/styles/fonts.css`, `scripts/build.mjs`).

## 1. Visual Identity & Mood

- **Archetype:** **Antipodean Almanac** — an independent Australian civic data & public-interest journal inspired by letterpress broadsheets, archival government ledgers, and *Works in Progress* / *The Guardian*'s desk pillar structure.
- **No SaaS bloat:** Zero Bootstrap/Quarto bundles, zero heavy rounded SaaS cards, zero drop-shadow clutter. Hierarchy comes from crisp typographic rules (`1px` and `4px double`), rag-paper surfaces, and disciplined desk-pillar accents.
- **Single Visual Language (Artwork Rule):** **Monochrome steel-plate civic & botanical architectural engravings** rendered onto flat desk-pillar colour grounds (`src/assets/home-cover.jpg`, `src/assets/desk-*.jpg`, plus `src/assets/brand/colophon-magpie.png`). Never mix painterly gouache, cartoon icons, or glossy 3D/photo-collage AI art onto Public Figures.

## 2. Colour Tokens (`src/styles/almanac.css`)

Theme toggles via `<html data-theme="dark">`.

| Token | Light (Archival Rag) | Dark (Archival Slate) | Role |
|---|---|---|---|
| `--bg` | `#F5F2EA` | `#14171F` | Page canvas |
| `--surface` / `--surface-ivory` | `#EAE5D9` / `#FBF9F4` | `#1D222E` / `#1A1F2B` | Inset panels / cards |
| `--ink` / `--ink-soft` / `--ink-muted` | `#181C26` / `#3D4454` / `#586071` | `#ECE8DD` / `#C5C1B5` / `#939AA9` | Ink hierarchy |
| `--rule` / `--rule-strong` | `#C8C4B8` / `#181C26` | `#2E3545` / `#D4CFC2` | Editorial rules |
| `--accent` / `--accent-soft` | `#163066` / `#26488E` | `#8AB0FA` / `#A9C5FF` | Letterpress ultramarine links & active state |
| `--brass` | `#A65E14` | `#E6A65C` | Antique brass highlights & dividers |
| `--good` / `--bad` | `#1A5C44` / `#96281B` | `#6AC79E` / `#F28B7E` | Archival eucalyptus / vermilion alerts |

**Desk Pillar Colours (8 desks — never invent ad-hoc rainbow colours):**
- FOI `#3D659E` · Housing `#C67C22` · Spend `#C24530` · Health `#2D7A6E` · Cost `#39754D` · Environment `#A85332` · Impact `#D9572B` · Crosslinks `#6E4F75`.

## 3. Typography (Self-Hosted in `src/fonts/`, `src/styles/fonts.css`)

- **Display & Long-Form Prose (`--font-display`, `--font-prose`):** `Source Serif 4` (`1.125rem` body, `1.66` line-height, `42rem` prose measure, `text-wrap: balance` headings, `text-wrap: pretty` paragraphs). Unlike `inthegame.blog` (which uses sans `Libre Franklin` for body/data UI), Public Figures runs serif for both display and article prose like a print journal.
- **UI & Navigation (`--font-ui`):** `Libre Franklin` (clean uppercase/sentence-case eyebrows, desk pills, nav links, controls, table headers).
- **Meta, Citations & Code (`--font-meta`):** `IBM Plex Mono` (FOI numbers, source dates, methodology codes, tabular figures).

## 4. Navigation, Menus, Buttons & Controls

- **Sticky letterpress masthead (`.masthead`):** `border-top: 4px double var(--accent)` + `border-bottom: 1px solid var(--rule-strong)`, `71rem` container (`--container-w`), unified charcoal `Source Serif 4` wordmark + single-row desk navigation + theme toggle.
- **Buttons & links:** Editorial ultramarine links (`text-decoration-thickness: 1px`, `text-underline-offset: 3px`); sharp rectangular (`0–3px` radius) primary buttons in `--ink` or `--accent`; secondary actions stay quiet underlined links or `1px` rule-bordered buttons.
- **Interactive tables & ledgers:** Every data ledger uses clickable `aria-sort` column headers, `tabular-nums`, compact default pagination, and inline plain-English source citations (`data.gov.au`, ABS, AIHW, AusTender).
