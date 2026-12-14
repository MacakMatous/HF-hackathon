# DESIGN.md — ReImageNet Interactive Explainer (Kubašta *Už vím proč* Edition)

## 1. Visual Theme & Aesthetic Direction
- **Reference Style:** Mid-century Czech technical-illustration and educational picture-book design inspired by Vojtěch Kubašta's *Už vím proč* ("Now I Know Why") spreads (Albatros).
- **Core Mood:** Playful, tactile, print-authentic, and editorial. Looks like a crisp 1960s illustrated field guide & mechanical cutaway diagram brought to life as an interactive quiz.
- **Strict Constraints:**
  - **No gradients** — flat color fills only.
  - **No drop shadows, blur, or glassmorphism** — depth comes strictly from `1.5px`–`2px` solid black-ink borders (`#181517`), hatching, numbered circular badges, and overlapping ribbon banners.
  - **No glossy SaaS icons or stock dark-mode UI** — light paper ground only (`color-scheme: light`), paired with thin black-ink line icons, stick-figure operators, and circular inset zoom bubbles.
  - **Print finishing:** Subtle paper grain on the cream ground and slight `2px`–`4px` color-fill misregistration inside custom SVG illustrations.

---

## 2. Color Palette & Tokens

| Token | Name | Hex | Usage |
| :--- | :--- | :--- | :--- |
| `--bg-ground` | Cream Ground | `#DBDACF` | Page canvas, even table rows, secondary panels |
| `--bg-parchment` | Warm Parchment | `#CFC6A8` | Muted callout bands, inset trays, history timeline cards |
| `--bg-card` | Bright Paper | `#FCFCFB` | Primary cards, specimen plates, text inputs, odd table rows |
| `--ink-primary` | Black Line | `#181517` | All primary text, `1.5px`–`2px` borders, ink outlines, stick figures |
| `--ink-secondary` | Umber Hatching | `#433C35` | Body copy, captions, cross-hatching, secondary labels |
| `--ink-earth` | Earth Brown | `#685E49` | Subtle borders, metadata, wood/ground fills |
| `--accent-red` | Vermilion Red | `#D90908` | Primary CTA, numbered circle badges, "MARKED WRONG" stamps |
| `--accent-terracotta` | Terracotta Red | `#B84A39` | Secondary warm highlights, brick/vehicle fills |
| `--accent-mustard` | Mustard Yellow | `#E2CF47` | Highlight bands, active pill fills, "annotator" surprise banner |
| `--accent-cobalt` | Cobalt Blue | `#1477CB` | Links, zero-shot SigLIP 2 model track, technical callouts |
| `--accent-sky` | Sky Wash | `#BBCAD0` | Sky/water fills, neutral status washes |
| `--accent-green` | Leaf Green | `#8E9E4F` | "MARKED CORRECT" stamps, positive delta bars, meadow fills |
| `--accent-olive` | Ochre Olive | `#AD9C67` | Earth/field fills, secondary chart series |
| `--accent-sage` | Sage Olive | `#7D7A68` | Muted foliage, disabled/inactive states |

---

## 3. Typography
- **Display / Ribbon Banners / Headings:** `"DIN Condensed", "Barlow Condensed", "Oswald", "Arial Narrow", "Helvetica Neue", sans-serif` (`--kb-display`), uppercase, bold (`700`–`800`), tight tracking (`0.04em`–`0.06em`).
- **Editorial / Personal Note / Quote:** `Georgia, "Times New Roman", serif` for warm, readable storytelling and pull-quotes.
- **Body & UI Controls:** `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`, `14px`–`15px`, `#181517` or `#433C35`.
- **Tabular Numbers / Class IDs / Code:** `ui-monospace, SFMono-Regular, Menlo, monospace` (`#730`, `+2.89 pp`, `47,979`).

---

## 4. Layout & Page Architecture
- **Container:** Centered `max-width: 1040px`, padding `14px 18px 24px`, single-column editorial flow with 2-column split stages inside interactive cards.
- **Border Radius:** Crisp `4px` on cards/inputs; `999px` (pill) only on round numbered badges (`1`–`4`) and specimen selector pills.
- **Border Weight:** `1.5px solid #181517` for standard cards/inputs; `2px solid #181517` for hero specimen frames and primary action buttons.

### Section Flow (Top to Bottom)
1. **Interactive Hook — "What Do You See?" Game**
   - Header: Condensed uppercase eyebrow (`FIELD GUIDE · REIMAGENET`) + bold prompt: *"What do you see?"*
   - Two-column stage:
     - **Left (60%):** Specimen photo inside a `2px solid #181517` Bright Paper (`#FCFCFB`) plate with specimen number badge (`#1`–`#4`), caption strip, and circular inset zoom bubble pointing to key details.
     - **Right (40%):** Playful answer panel:
       - Quick-click primary button (e.g., **`Tractor`**) in Vermilion Red (`#D90908`) or Bright Paper with `2px` ink border.
       - Text input (`#FCFCFB`, `1.5px solid #181517`) with placeholder *"Or type what you see..."* + `Submit` button.
       - **Feedback Card (revealed on answer):**
         - *If user picks `Tractor`:* Vermilion Red stamp **`NO, SORRY — IMAGENET-1K SAYS: PLOW`** + concise 1-sentence reveal.
         - *If user types `plow` (case-insensitive):* Mustard Yellow (`#E2CF47`) celebratory banner **`ARE YOU ONE OF THE ORIGINAL ANNOTATORS?! WOW, YOU GOT IT RIGHT!`** + subtle/muted reveal below explaining why `tractor` was rejected.
         - *If user types multi-label (`plow tractor`):* Note explaining ImageNet-1k only allowed **one** label.
   - Specimen round switcher pills at top/bottom: `1. Tractor / Plow`, `2. Digital Watch / Stopwatch`, `3. Dalmatian & Cherries`, `4. Rock Crab / Fiddler Crab`.
2. **Why It Happened — Single-Label & Context Bias Strip**
   - 4 numbered rounded panels (`1`–`4`) with red circular badges (`#D90908`) and ribbon titles:
     1. *Search-Scraped & Binary MTurk* (yes/no verification without alternatives)
     2. *Cow in a Meadow* (Beery et al., 2018 — high-confidence context shortcut)
     3. *Cow on a Beach* (same cow, failed when background changed)
     4. *Re-Grading the Exam* (7 trained annotators + MLLM/detector check across `50,000` photos)
3. **The Paper & Personal Note**
   - Warm Parchment (`#CFC6A8`) editorial card with Georgia serif body explaining how text lowercasing + 80-template prompting and subset filtering (`--no-strict-an` vs. `--strict-an`) affect the evaluation, and why locking the model while flipping the key made it click.
4. **Same Data, Two Architectures (Illustrated Flow + Results)**
   - Kubašta-style SVG flow diagram showing **one shared input (`47,979` images)** branching into two distinct model tracks:
     - **Cobalt Blue (`#1477CB`) Track:** `SigLIP 2 SO400M` (Zero-Shot / Language-Supervised, 80 lowercased prompts) → `81.74% → 84.63%` (`+2.89 pp`).
     - **Terracotta/Umber Track:** `EVA-02-Large` (ImageNet-Supervised) → `91.39% → 91.80%` (`+0.41 pp`).
   - Collapsible/tabbed full dataset comparison table & sample disagreements.
5. **Closing Section — Quote, History, "What I Left Out", & Disclaimer**
   - Editorial pull-quote in `Georgia` serif: *"ImageNet gave vision researchers a shared exam. ReImageNet asks whether the answer key was complete."*
   - Compact 2009–2026 ImageNet timeline strip.
   - **"What I Left Out"** card with source links (arXiv, Official Repo, ReImageNet Dataset, Harbor Task, Modal Runner, `results.json`, `test.sh`, Beery et al. 2018, Beyer et al. 2020).
   - Footer badge: **`UNOFFICIAL REPRODUCTION · HUGGING FACE HACKATHON 2026`**.

---

## 5. Component Specs for Stitch Preview
- **Primary Button (`.kb-btn-primary`):** Background `#D90908`, text `#FCFCFB`, font `--kb-display` uppercase `15px` bold, border `2px solid #181517`, radius `4px`, `padding: 10px 16px`, zero shadow. Hover: `#B84A39`.
- **Secondary / Choice Button (`.kb-btn-choice`):** Background `#FCFCFB`, text `#181517`, border `2px solid #181517`, radius `4px`. Active/selected: background `#E2CF47`.
- **Text Input (`.kb-input`):** Background `#FCFCFB`, text `#181517`, border `1.5px solid #181517`, radius `4px`, `padding: 10px 12px`, zero shadow. Focus outline: `2px solid #1477CB`.
- **Numbered Panel Card (`.kb-panel-card`):** Background `#FCFCFB`, border `1.5px solid #181517`, radius `4px`, top-left `26px` circle badge (`#D90908`, `#FCFCFB` number) overlapping a `#E2CF47` ribbon title bar.
- **Status Stamp (`.kb-stamp`):** Monospace uppercase badge, `2px solid` border (`#8E9E4F` for `MARKED CORRECT`, `#D90908` for `MARKED WRONG`), `padding: 4px 10px`, `letter-spacing: 0.08em`.
