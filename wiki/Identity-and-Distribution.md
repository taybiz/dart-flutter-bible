# 16. App Identity & Distribution

§8 is the Flutter ring — the app runs. §15 is the platform — the app has somewhere to run. Neither says what the app *is* when it arrives on a device: a name, a face, a version, a store listing. That is this section. The doctrine does not stop at "the code is clean" — an app that ships is a *product* on a device, and a product wearing the framework's starter assets is not finished.

**The rule: an app ships with its own identity, or it does not ship.** The framework default is a placeholder, not a brand.

### 16.1 The default is not an identity

Every shipped app carries a **real icon set, a real app name, and a real theme**. The framework's starters — the Flutter "F" launcher icon, a `com.example.<app>` application id, the stock Material grey — are scaffolding you delete before release, not a look you ship. Shipping them is shipping an app called *Untitled*.

This is a correctness rule with a quiet failure mode, not a cosmetic taste rule. The tree can be clean, analyzed, tested, and licensed, and the app still go to a store under the stock icon — because none of those gates can see a *device*. Identity is decided at bootstrap (§9), not discovered at publish time, for the same reason a README claim is fixed in the change that breaks it (§1.6): the later you notice, the more has to be redone — here, a rebuild and a republish.

### 16.2 The icon set — one source mark, every target

A launcher icon is not a file; it is a **set**, and each platform reads a different member. The set ships for **every target the app builds for**, not only the one a store asked about:

| Target | What the launcher or store actually reads |
|---|---|
| **Android** | an **adaptive icon** (`res/mipmap-anydpi-v26/ic_launcher.xml`, a `background` + `foreground` pair) with a `drawable-<dpi>/ic_launcher_foreground` at the 108dp safe zone and a `values/ic_launcher_background` colour — **and** the legacy `mipmap-<dpi>/ic_launcher.png` bitmaps, because tooling (F-Droid's `fdroidserver` among it) still reads the PNGs |
| **iOS / macOS** | the `AppIcon` asset catalog (iOS); a `.icns` (macOS). An iOS icon is **opaque** — the OS composites it, so a transparent PNG shows as black |
| **Web** | `favicon` plus maskable PWA icons (`Icon-192`, `Icon-512`, `Icon-maskable-*`) |
| **Windows / Linux** | a `.ico`; a png set rendered at the theme's sizes |

Two rules keep the set honest:

- **One source mark, generated — never hand-drawn per platform.** A single tool (the `tool/make_icons.py` pattern from `learn_me_flutter`) renders every member from one master art and one background colour, so the set cannot disagree with itself and a re-render is byte-identical. Hand-drawing six targets is how five of them go stale.
- **The adaptive pair is the one you will miss, and the one modern Android actually uses.** A bare `ic_launcher.png` with no `mipmap-anydpi-v26` is a squashed bitmap inside whatever mask the launcher imposes. The web maskable icon and the Android foreground are the **same art at the same safe zone** (usually the mark at ~72%), which is exactly why one generator produces both.

### 16.3 The gate that keeps the icon

An icon is the artifact a refactor deletes without noticing, so the set is **graded, not trusted**: a verify step asserts the adaptive XML exists, the foreground exists at the right dp, the background colour is defined, and the legacy PNGs are present. `learn_me_flutter`'s `tool/verify_beta_apk.sh` grades the adaptive pair for exactly this reason — so a later build cannot drop it silently. This is the §14 pattern applied to assets: what a gate can check, a gate checks.

### 16.4 The name is permanent

The **display name** and the **application id / bundle id** are declared once, at bootstrap, and are stable thereafter. The application id is the app's permanent identity on a store: changing it after publish is a *new* app, not an update — so it is chosen deliberately (`com.<owner>.<app>`), and `com.example.*` never ships. A display name is cheap to change; the id is a migration, so settle the id before the first publish.

### 16.5 "Shipped" means the store copy moved

An app is shipped when it is built as a **release artifact and delivered** — to a store (F-Droid, a platform store) or a signed build to a device. *Which* artifact that is per target — an MSIX on Windows, a signed APK/AAB on Android — and how it is built and signed is §18. The same no-hosted-CI rule holds (§2.10): the release is a script we run, not a hosted job. And the same read-back rule as the wiki holds — **shipped means the published artifact carries the identity, verified by reading it back**, not "the build succeeded". A build that was never published, or was published from a tree the identity gate did not see, is not shipped.

The store listing is part of the identity too: it carries the name, the icon (from the set), a terse summary, and the licence (§14). A listing that disagrees with the app is a second truth (§1.3) — keep one.

### 16.6 Review — a shipped app carries identity

The review checklist asks one question (§10.27): does a shipped app carry a **real icon set** (adaptive + legacy + each target), a **real name** (not `com.example.*`), and a **real theme** — or is it still wearing the framework's starter assets? Everyone can see the icon; nobody sees the architecture until they open the code.

---

---
[Home](Home) · [README](https://github.com/taybiz/dart-flutter-bible)
