# UI Design Specification: AI GitHub Repository Analyzer
**Phase:** 01-ui-redesign  
**Status:** DRAFT / APPROVED FOR IMPLEMENTATION  
**Theme Aesthetic:** Warm Editorial Tech / Figma Clean Modern  

---

## 1. Executive Summary & Design Principles

This UI specification replaces all informal emojis with a professional, vector-sharp Figma/Material symbol design language. The visual identity shifts from generic dark-mode gradients to a refined, high-contrast editorial palette featuring an ivory/warm paper canvas (`#FFFCF2`), deep charcoal typography (`#252422`), a dark taupe-slate command sidebar (`#403D39`), and purposeful flame/terracotta accents (`#EB5E28`).

### Core Pillars
1. **Zero Consumer Emojis:** All status indicators, navigation tabs, tree items, and badges use Figma-grade vector symbols or Streamlit Material Symbols (`:material/icon_name:`).
2. **Warm High-Contrast Palette:** `#FFFCF2` provides a glare-free, organic light workspace; `#403D39` provides an authoritative, grounding navigation rail; `#252422` guarantees WCAG AAA legibility.
3. **Structured Information Hierarchy:** Clean bordered cards, structured metadata rows, and native `st.chat_message` components replace noisy gradients.
4. **Streamlit Modern Standards:** Full compatibility with Streamlit 1.63+, deprecating legacy `use_container_width` and adopting semantic container borders.

---

## 2. Color System & Design Tokens

### 2.1 Color Tokens

| Token Name | Hex Code | Role | Contrast Ratio |
|---|---|---|---|
| `--color-canvas-bg` | `#FFFCF2` | Main page canvas background | Base light |
| `--color-text-primary` | `#252422` | Primary body text, headings, data values | 14.8:1 against `#FFFCF2` (WCAG AAA) |
| `--color-text-muted` | `#66615B` | Captions, subtitles, secondary metadata | 5.2:1 against `#FFFCF2` (WCAG AA) |
| `--color-sidebar-bg` | `#403D39` | Left navigation/control sidebar | Base dark |
| `--color-sidebar-text` | `#FFFCF2` | Sidebar headings, labels, button text | 10.4:1 against `#403D39` (WCAG AAA) |
| `--color-sidebar-muted`| `#CCC5B9` | Sidebar helper text, footer notes | 5.8:1 against `#403D39` (WCAG AA) |
| `--color-sidebar-input`| `#2B2825` | Sidebar input backgrounds | Dark recessed |
| `--color-accent` | `#EB5E28` | Primary CTA buttons, active tabs, highlights | Brand focal color |
| `--color-surface-card` | `#FFFFFF` | Elevated metric cards, panels, containers | Crisp contrast on ivory |
| `--color-surface-muted`| `#F6F2E9` | Secondary containers, table header fills | Subtle warm layer |
| `--color-border` | `#E6DFD3` | Card borders, dividers, tab borders | Soft structural definition |
| `--color-border-dark` | `#56524D` | Sidebar dividers and input borders | Subtle dark definition |

### 2.2 Semantic Status Colors

| State | Accent Hex | Surface Tint | Figma / Symbol Token |
|---|---|---|---|
| **Success / High Score (70-100)** | `#2B7A4B` | `#EBF5EE` | `:material/check_circle:` |
| **Warning / Medium Score (40-69)** | `#C05621` | `#FDF2E9` | `:material/warning:` |
| **Error / Low Score (0-39)** | `#C53030` | `#FDF0F0` | `:material/error:` |
| **Information / Neutral** | `#2B6CB0` | `#EBF4FA` | `:material/info:` |

---

## 3. Typography & Spacing Scale

- **Primary Font:** Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif
- **Code & AST Font:** "JetBrains Mono", "SFMono-Regular", Consolas, "Courier New", monospace
- **Scale:**
  - `Display / Hero`: `2rem` (32px), Weight 700, Line Height 1.2
  - `H1 / Section`: `1.5rem` (24px), Weight 700, Line Height 1.3
  - `H2 / Subheader`: `1.25rem` (20px), Weight 600, Line Height 1.35
  - `Body`: `0.95rem` (15px), Weight 400, Line Height 1.55
  - `Caption / Meta`: `0.85rem` (13.5px), Weight 400, Color `#66615B`
  - `Code Inline / Block`: `0.85rem` (13.5px), Weight 500

---

## 4. Figma Vector Symbol & Icon Mapping

All emojis from the legacy interface are explicitly mapped to standardized Figma / Google Material Symbols:

| UI Location | Legacy Emoji | Figma / Material Symbol Token | Rationale |
|---|---|---|---|
| Browser Tab Icon | 🔍 | `:material/terminal:` | Professional developer tooling identity |
| Sidebar Brand | 🔍 AI GitHub Analyzer | `:material/terminal: AI GitHub Analyzer` | Unified engineering branding |
| Sidebar Input Label | 📎 GitHub Repository URL | `:material/link: GitHub Repository URL` | Semantic link icon |
| Analyze Action Button | 🚀 Analyze Repository | `:material/play_arrow: Analyze Repository` | Direct, crisp operational CTA |
| Powered By: AST | 🐍 Python AST | `:material/code: Python AST` | Clean code parser symbol |
| Powered By: OpenAI | 🤖 OpenAI | `:material/psychology: OpenAI` | Cognitive AI symbol |
| Powered By: FAISS | 🔎 FAISS | `:material/database: FAISS` | Vector database representation |
| Status: Analyzing | ✅ Analyzing: | `:material/check_circle:` | Standard status icon |
| Header Hero | 🔍 AI GitHub Repository... | Vector badge + `:material/manage_search:` | Editorial headline |
| Tab 1: Overview | 📊 Overview | `:material/dashboard: Overview` | Clean dashboard symbol |
| Tab 2: Structure | 🗂️ Structure | `:material/account_tree: Structure` | Tree structure symbol |
| Tab 3: Code Analysis | 🔬 Code Analysis | `:material/code_blocks: Code Analysis` | AST / code metrics symbol |
| Tab 4: Dependencies | 📦 Dependencies | `:material/inventory_2: Dependencies` | Package registry symbol |
| Tab 5: Code Quality | ✅ Code Quality | `:material/verified: Code Quality` | Quality badge symbol |
| Tab 6: AI Insights | 🤖 AI Insights | `:material/psychology: AI Insights` | AI neural / reasoning symbol |
| Tab 7: Ask AI | 💬 Ask AI | `:material/chat: Ask AI` | Chat conversation symbol |
| Overview Metrics | 📁 Total Files | `:material/description: Total Files` | Standard file symbol |
| Overview Metrics | 📝 Lines of Code | `:material/format_list_numbered: LOC` | Clean line metric symbol |
| Overview Metrics | 🐍 Python Files | `:material/code: Python Files` | Source language symbol |
| Overview Metrics | ⚙️ Source Files | `:material/source: Source Files` | Source asset symbol |
| Overview Metrics | 🔧 Functions | `:material/functions: Functions` | Mathematical function symbol |
| Overview Metrics | 🏗️ Classes | `:material/category: Classes` | Object / archetype symbol |
| Overview Metrics | 📋 Imports | `:material/input: Imports` | Dependency input symbol |
| Meta: Stars | ⭐ stars | `:material/star: stars` | Star rating symbol |
| Meta: Forks | 🍴 forks | `:material/call_split: forks` | Branching / fork symbol |
| Meta: Language | 🔧 Python | `:material/code: Python` | Language badge |
| File Tree Items | 📁 folder / 📄 file | `:material/folder:` / `:material/description:` | Consistent vector tree tokens |
| Code Complexity | 🟢 / 🟡 / 🔴 | `:material/circle:` or styled status badges | Precision status pills |
| Async Badge | ⚡ | `:material/bolt: ASYNC` | Crisp vector badge |
| Docstring Badge | 📝 | `:material/notes: DOC` | Documentation badge |
| Issue Categories | 🔴 / 🟡 / 🟢 | `:material/error:`, `:material/warning:`, `:material/info:` | WCAG compliant severity pills |
| Chat Avatars | 🧑 You / 🤖 AI | `:material/person:` / `:material/smart_toy:` | Clean modern persona icons |

---

## 5. Component Specifications & Layout Architecture

### 5.1 Sidebar (`#403D39`)
- **Container:** Solid dark slate `#403D39`, border-right `1px solid #56524D`.
- **Title Block:** Brand badge with ivory icon and text.
- **Form Inputs:** 
  - Background `#2E2B27`, border `1px solid #5C5852`, focus ring `2px solid #EB5E28`.
  - Placeholder color `#A8A29A`, input text `#FFFCF2`.
- **Primary CTA Button:**
  - Background `#EB5E28`, text `#FFFFFF`, border-radius `6px`, font-weight `600`.
  - Hover state: `#D54F1C`.
- **Footer / Badges:**
  - Color `#CCC5B9`, font-size `0.85rem`.

### 5.2 Top Repository Metadata Strip
- Rendered in a clean bordered container (`#FFFFFF` background, border `1px solid #E6DFD3`, border-radius `8px`).
- Shows 4 equal columns with repo full name, stars, forks, and primary language, with micro-vector icons.

### 5.3 Metric Cards
- Replaces gradient purple boxes with high-legibility cards:
  - Surface: `#FFFFFF`
  - Border: `1px solid #E6DFD3`
  - Border-Radius: `8px`
  - Accent Indicator: `3px` solid top border in `#EB5E28` (or semantic color)
  - Label: `#66615B`, uppercase tracking `0.04em`, font-size `0.8rem`
  - Value: `#252422`, bold `1.6rem`

### 5.4 Code Quality Scoreboard
- Circular or solid badge layout:
  - High (>=70): Surface `#EBF5EE`, text & border `#2B7A4B`
  - Medium (40-69): Surface `#FDF2E9`, text & border `#C05621`
  - Low (<40): Surface `#FDF0F0`, text & border `#C53030`
- Clear breakdown table grouped by severity with vector status pills.

### 5.5 File Tree Inspector
- Clean terminal-style viewer with dark background (`#252422`), subtle monospace text (`#FFFCF2`), and vector branch cues (`└── `, `├── `).

### 5.6 Chat Experience (Ask AI)
- Built on Streamlit's native `st.chat_message`:
  - User messages: clean elevated card with `:material/person:` avatar.
  - Assistant messages: warm ivory card (`#F6F2E9`) with `:material/smart_toy:` avatar.
- Suggestion prompts rendered as clean pill buttons (`st.pills` or outline buttons) with `:material/lightbulb:`.

### 5.7 Language Distribution Chart (Plotly)
- Cohesive categorical palette matching the design tokens:
  `["#EB5E28", "#403D39", "#8A817C", "#BC6C25", "#2B7A4B", "#4A5568", "#CCC5B9"]`
- Background: transparent to seamlessly match canvas `#FFFCF2`.
- Font: `#252422`.

---

## 6. Streamlit Configuration Contract (`.streamlit/config.toml`)

```toml
[theme]
base = "light"
primaryColor = "#EB5E28"
backgroundColor = "#FFFCF2"
secondaryBackgroundColor = "#F6F2E9"
textColor = "#252422"
font = "sans-serif"

[theme.sidebar]
backgroundColor = "#403D39"
secondaryBackgroundColor = "#2E2B27"
textColor = "#FFFCF2"

[server]
headless = true
enableCORS = false
enableXsrfProtection = true
```

---

## 7. Verification & Acceptance Criteria
1. **Zero Emojis:** Grep search across `frontend/app.py` yields 0 instances of unicode emojis.
2. **Color Conformity:**
   - Background canvas rendered at `#FFFCF2`.
   - Sidebar rendered at `#403D39`.
   - Typography rendered in `#252422` with muted elements in `#66615B`.
   - Accent buttons and active tabs styled with `#EB5E28`.
3. **No Deprecated Parameters:** All instances of `use_container_width=True` removed or replaced with modern width parameters.
4. **Contrast & Readability:** All text elements meet or exceed WCAG 2.1 AA contrast requirements.
5. **Full Functionality Intact:** Analysis workflow, tree rendering, AST inspection, chat, and plotly charts run without regressions.
