# 17. Theming

§15 decides *which design language* a platform gets — Cupertino on Apple, Material everywhere else. This section decides the app's **own** look within that language: its colour, type, icons, spacing, and its answer in the dark. One theme, both brightnesses, one source; the values come from tokens, never from a literal typed into a widget.

### 17.1 One theme, from one source

One function builds the theme for a brightness, and **both light and dark come off it** — one seed, one Material version, one place to change. `learn_me_flutter`'s `learnMeTheme(Brightness)` is the shape: `ColorScheme.fromSeed(seedColor: …, brightness: …)` with `useMaterial3: true`.

- **Never a second hand-written `ThemeData`.** Two theme objects drift; one function cannot drift from itself.
- **Never a light theme with no dark answer.** An app whose root builds a light theme and sets no `darkTheme` has no answer to give when the OS is dark — that is a defect, not a missing feature (§17.2).

### 17.2 Dark mode is required

Both brightnesses ship. `ThemeMode.system` is the default, overridable by a stored user preference held as **app settings**, not config (§13). A screen built since the theme existed takes its colour from the theme — which is what makes a second brightness a theme and not a rewrite.

### 17.3 Colour comes from tokens — never a literal

Colour traces to a **single token source**; a widget never retypes a hex. For an estate surface that source is the estate's brand tokens (its `tokens/` directory is the machine source of truth for colour), and this is the §1.3 D.R.Y. rule applied to colour: a value repeated in two places is a second truth that drifts. Two consequences are doctrine, not taste:

- **A semantic state carries an icon and a label, never hue alone.** Info / success / warning / danger each name themselves; a red-versus-green pass-fail that leans on colour is the commonest accessibility failure in a dashboard, and it is invisible to the ~8% of readers with a red-green deficiency.
- **Contrast is measured, not assumed.** WCAG 4.5:1 for body text, 3:1 for large text and graphics — a hue that looks strong can fail, so the numbers are measured when a token moves and recorded with the guide, not remembered.

### 17.4 Type and icons are single systems, not grab-bags

- **One type scale.** The family falls out of §15's adaptive layer (the platform's own face on Apple, Material's elsewhere); the *scale* is the app's and is applied consistently.
- **One icon style.** A single family at a single weight/fill — Material Symbols (one variant) off-Apple, Cupertino Icons on Apple — sized on a scale. A screen that mixes outlined and filled, or two families, reads as unresolved.

### 17.5 Spacing and elevation come from a scale

Spacing steps off one scale (a 4/8 grid, or Material's), and elevation comes from the theme. Ad-hoc pixel values and per-widget shadows are how two screens that should match stop matching.

### 17.6 The theme is a seam, and raw colour is a violation

`ThemeData` is built at the **composition root** (§8.2) and handed to `MaterialApp`; screens read `Theme.of(context)` / `ColorScheme` and never construct their own colour. A literal `Color(0xFF…)` in widget code is a violation — it cannot follow dark mode and cannot be re-themed. Where it can be, this is **gated**: a test that the tree carries no raw colour literal outside the theme file, the same self-enforcing shape as the dependency-license gate (§14.4).

### 17.7 Review — theming

The review checklist asks (§10.28): one theme function, **both** brightnesses off it, no raw colour literals outside it, colour traceable to the tokens, semantic states carrying icon + label — and the app's look arriving through the theme, not per-widget?

---

---
[Home](Home) · [README](https://github.com/taybiz/dart-flutter-bible)
