# 18. Packaging & Installers

§15 is the platform the app *runs on*; §16 is what the app *is* when it arrives — a name, an icon, a version. Neither says which **file** a user or a store actually receives. That is this section: the artifact that stands between "the build is green" and "the app is installed".

**The rule: an app ships as its platform's package, signed — or it is not shipped.** `flutter build` emits a directory; a directory is not a release.

### 18.1 The build output is not the release artifact

`flutter build windows` writes a *folder* — an `.exe` beside a `data/` directory and the Flutter and plugin DLLs; `flutter build linux` a tree with an `.so` and its assets; the Android build a raw `.apk`/`.aab`. Nothing installs a *folder*: a user does not copy a directory into place, and a store will not accept one. The release artifact is the shape the target's users and its store already know how to receive — an MSIX, an installer `.exe`, a **signed** APK/AAB, a `.deb`/AppImage/Flatpak, an `.ipa`. "It runs from `build/…/Release/` on my machine" is not shipped (§16.5), and a bundle that never left the build box is not a product.

### 18.2 What each target receives

| Target | The release artifact | Signed with | Delivered via |
|---|---|---|---|
| **Android** | a **signed APK** (per-ABI split) for F-Droid and direct installs; an **AAB** for Play | the repo's keystore (the estate `backup_*_release_signing` pattern) | the estate / F-Droid repo — a bumped `versionCode` and fastlane `metadata/`; Play |
| **Windows** | an **MSIX** (`msix` package, `dart run msix:create`) — the modern package; a classic installer (Inno Setup via `inno_bundle`) when a wizard is wanted; a portable ZIP for a no-install hand-out | a **code-signing certificate** (the MSIX default self-signed *test* certificate is DEV ONLY) | direct download; a `winget` manifest |
| **Linux** | a **`.deb`**, an **AppImage**, or a **Flatpak** — pick one as primary | a GPG key, if it serves a repo | a distro or estate repo; direct |
| **Web** | a static bundle | TLS at the host | any static host |
| **iOS / macOS** | an **`.ipa`** / a **notarized** `.app` | Apple developer certificate; **notarization** for a direct Mac download | TestFlight / App Store; notarized direct |

Doctrine states the requirement and the behavior; *which tool* produces the file is the app's call — the same stance as §8.2 and §15.4.

### 18.3 Windows defaults to MSIX

On Windows the endorsed package is **MSIX**: it is what Flutter's own *building for Windows* page points at, and the `msix` pub package runs `flutter build windows` and wraps the result in one step (`dart run msix:create`). Two consequences the platform forces, and both land on doctrine already written elsewhere:

- **The container.** An MSIX runs inside a package *container*: nothing writes beside the executable, and a loose config or database file dropped next to the `.exe` will not work once it ships. Data and config go to the OS-convention location — `%APPDATA%` / `%LOCALAPPDATA%`, **asked for, never composed** (§13.4, §15.6) — and the identity §16 assumes (a stable application id, a store listing) is what the manifest declares.
- **Signing is mandatory, not cosmetic.** Windows will not install an *unsigned* MSIX. The package defaults to a self-signed **test** certificate — fine for a local smoke-test, useless for distribution, because every user would first have to install and trust your certificate by hand. A release MSIX is signed with a real **code-signing certificate** (OV/EV). The same certificate is what a plain `.exe` installer wants so SmartScreen stops warning on first run, so — like the Android keystore — it lives **once** for the estate and the packaging script reads it as an input.

A portable ZIP and a classic installer stay legitimate when a user wants no install, or the container is genuinely wrong for the app. But the MSIX is the default, and a bare unsigned Release folder is **not** a Windows release at all.

### 18.4 A release artifact is a script, not a hosted job

Packaging is a `melos run <task>` script (§2.1), one per target, sitting beside the build — so the artifact a human ships is exactly the one the scripts produce, on the box, with no hosted runner (§2.10, §10.24). Signing keys and certificates are **inputs the script reads** from the estate's signing store (the `backup_*_release_signing` pattern); they are never committed and never pasted into a command line.

### 18.5 The artifact carries the identity — verified by reading it back

The §16 identity is a property of the *artifact*, not of the source tree: the icon set (§16.2) is compiled into it, its name and version sit in its manifest, its licence (§14) is in its listing. The verify step of §16.3 reads the **built package**, not the repository — because §16.5's "shipped = the store copy moved" only holds if the file that moved carried the identity. A green build is not evidence; the artifact is.

---

---
[Home](Home) · [README](https://github.com/taybiz/dart-flutter-bible)
