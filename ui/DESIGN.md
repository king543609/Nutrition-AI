```markdown
# Design System Specification: The Jurisdictional Editorial

## 1. Overview & Creative North Star: "The Modern Archivist"
This design system moves away from the sterile, modular appearance of typical legal platforms. Our Creative North Star is **"The Modern Archivist."** It seeks to evoke the tactile authority of a prestigious law library combined with the effortless precision of a modern digital atelier.

By utilizing high-contrast typography scales and intentional asymmetry, we break the "template" look. We favor breathing room over density, and tonal layering over structural borders. The result is a signature interface that feels curated, authoritative, and profoundly trustworthy—less like a software tool and more like a premier legal consultation.

---

## 2. Colors: Depth and Tonal Sophistication
The palette is built on a foundation of "Legal Blue" (`primary_container`) and a gallery-grade Off-white (`background`). We avoid the vibrancy of standard tech blues in favor of deep, ink-like tones that suggest historical weight.

### The "No-Line" Rule
To achieve a high-end editorial feel, **1px solid borders are strictly prohibited** for sectioning. Structural boundaries must be defined solely through background color shifts. Use `surface_container_low` for secondary sections sitting on a `surface` background. Let the change in tone define the edge, not a stroke.

### Surface Hierarchy & Nesting
Treat the UI as a series of physical layers—stacked sheets of fine parchment.
- **Base Layer:** `surface` (#F8F9FA)
- **Content Blocks:** `surface_container_low` or `surface_container_highest` for nested importance.
- **Overlays:** Use `surface_container_lowest` (#FFFFFF) for the highest visual prominence (e.g., active cards), creating a soft, natural lift.

### The "Glass & Gold" Signature
- **Glassmorphism:** For floating navigation or action bars, use `surface` with a 70% opacity and a `20px` backdrop-blur. This keeps the UI integrated and prevents it from feeling "pasted on."
- **Signature Textures:** Incorporate subtle linear gradients (from `primary` to `primary_container`) on primary CTAs. This adds "visual soul"—a slight sheen that feels like polished leather or high-quality ink.
- **Gold Accents:** The `tertiary` (#735C00) and `tertiary_container` (#CBA72F) are reserved for iconography and micro-interactions, acting as a "seal of quality."

---

## 3. Typography: The Editorial Voice
We pair the intellectual rigor of a serif with the functional clarity of a sans-serif.

*   **The Hero (Newsreader):** Used for `display` and `headline` tiers. The high x-height and sharp serifs convey a sense of legacy and legal record. Use `display-lg` (3.5rem) with tighter letter-spacing (-0.02em) for an editorial, magazine-style header.
*   **The Workhorse (Inter):** Used for `title`, `body`, and `labels`. Inter provides the "Trustworthy" pillar of our system. It is neutral, legible, and balanced.

**Hierarchy Note:** Always lead with a Newsreader headline. It establishes the "voice" of the page before Inter handles the "data."

---

## 4. Elevation & Depth: Tonal Layering
Traditional drop shadows are often too aggressive for a sophisticated legal UI. We prioritize **Tonal Layering**.

*   **The Layering Principle:** Place a `surface_container_lowest` card on a `surface_container_low` section. This creates a "soft lift" that is perceptible but invisible to the untrained eye.
*   **Ambient Shadows:** For elements that truly float (Modals, Tooltips), use a shadow tinted with `on_surface`.
    *   *Shadow Spec:* `0px 12px 32px rgba(25, 28, 29, 0.06)`. This mimics soft, natural gallery lighting.
*   **The "Ghost Border" Fallback:** If a border is required for accessibility (e.g., input fields), use `outline_variant` at 20% opacity. Never use 100% opaque borders.

---

## 5. Components: Refined Utility

### Buttons
- **Primary:** `primary_container` background with `on_primary_container` text. 12px (`md`) rounded corners. A subtle gradient (5% shift) from top to bottom adds a premium feel.
- **Secondary:** Transparent background with a `Ghost Border` (`outline_variant` @ 20%).
- **Tertiary:** Text-only, using `primary` for the font color. Reserved for low-emphasis actions.

### Cards & Lists
- **The Forbid Rule:** Divider lines between list items are forbidden. 
- **The Solution:** Use vertical white space (16px - 24px) or a subtle alternating background shift (`surface` to `surface_container_low`) to separate content.
- **Card Styling:** 12px corner radius. No border. Use `surface_container_lowest` to make cards "pop" against the off-white background.

### Input Fields
- **Default State:** Background `surface_container_highest` with no border.
- **Active State:** A `Ghost Border` appears using `primary` at 40% opacity.
- **Labels:** Use `label-md` in `on_surface_variant` (Slate Gray) for an understated, professional look.

### Specialized Component: The "Affidavit" Header
A custom component for this system: A large-scale `display-md` Newsreader headline paired with a `tertiary` (Gold) horizontal rule that only spans 40px, signaling the start of a premium content section.

---

## 6. Do’s and Don'ts

### Do:
- **Use "White Space" as a tool:** Think of it as a luxury. High-end design breathes.
- **Embrace Asymmetry:** Align a headline to the left but offset the body text to the right by one column to create an editorial layout.
- **Prioritize Tonal Shifts:** Use the `surface_container` tokens to create hierarchy before reaching for a shadow.

### Don't:
- **Do not use 1px black or grey borders.** They look "default" and "cheap."
- **Do not use standard blue (#0000FF).** Only use the defined `primary_container` (Legal Blue).
- **Do not crowd the UI.** If a screen feels busy, remove elements rather than making them smaller.
- **Do not use Newsreader for body text.** Serifs at small sizes hinder readability in functional applications.