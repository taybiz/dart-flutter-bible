# 12. Sources of Truth

- **This document.** The bible. Canonical.
- Skill: `dart-clean-architecture` (procedures, pitfalls, reference files) — loads this doc on bootstrap/review.
- `example/` — `bible_samples`: gate-tested executable samples of the doctrine (`dart analyze --fatal-infos --fatal-warnings` + `dart test`, via `melos run verify`).
- [Dagger](https://dagger.io) — the recommended container engine for running the melos gate (§2.10); recommended, not required.
- [Melos migration guide](https://melos.invertase.dev/~melos-latest/guides/migrations) — melos.yaml → pubspec workspace migration.
- [Melos changelog](https://github.com/invertase/melos/blob/main/packages/melos/CHANGELOG.md) — where script-schema breaks and `analyze` fixes land first; check it before pinning (§2).
- [dart_arch_test](https://pub.dev/packages/dart_arch_test) — ArchUnit-style architecture tests over the resolved import graph (`package:` URIs); the CI gate for package-boundary direction.
- [Drift docs](https://drift.simonbinder.eu/) — ORM, DAOs, custom executors.
- [fpdart](https://pub.dev/packages/fpdart) — ^1.2.0 stable; v2-dev off-limits.
- [shouldly](https://pub.dev/packages/shouldly) — the "should be" idiom.
- [mocktail](https://pub.dev/packages/mocktail), [equatable](https://pub.dev/packages/equatable) (latest stable major — `3.x` today; not pinned), [sembast](https://pub.dev/packages/sembast).
- [defaultTargetPlatform](https://api.flutter.dev/flutter/foundation/defaultTargetPlatform.html) — the platform input an adaptive UI reads (§15.1); defined on web, desktop, and in tests.
- [Nordic UART Service (NUS)](https://docs.nordicsemi.com/bundle/ncs-latest/page/nrf/libraries/bluetooth/services/nus.html) — the standard BLE serial bridge (write to RX `…0002…`, receive on TX `…0003…`); what a BLE UART adapter speaks (§15.4).
- [Web Serial API](https://developer.chrome.com/docs/capabilities/serial) — Chromium-desktop serial access for the web target (§15.3).
- [Android adaptive icons](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive) — the background/foreground pair and the 108dp safe zone a modern launcher reads (§16.2).
- [Apple app icons](https://developer.apple.com/design/human-interface-guidelines/app-icons) — the opaque `AppIcon` catalog and its grid (§16.2).
- [Web app manifest — icons](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Manifest) — `favicon` and maskable PWA icons (§16.2).
- [Material 3](https://m3.material.io/) and [`ColorScheme.fromSeed`](https://api.flutter.dev/flutter/material/ColorScheme/ColorScheme.fromSeed.html) — the seed-based colour system one theme function is built from (§17.1).
- [WCAG 2.2 — Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) — the 4.5:1 / 3:1 numbers a theme measures against, not assumes (§17.3).
- Estate brand tokens — the machine source of truth for colour on estate surfaces (`tokens/`); a theme references them and never retypes a hex (§17.3).
- [Building Windows apps with Flutter](https://docs.flutter.dev/platform-integration/windows/building) — the release bundle, and MSIX named as the modern Windows package format (§18.1, §18.3).
- [`msix` package](https://pub.dev/packages/msix) — builds and wraps the Flutter Windows bundle into a signed MSIX in one step (§18.2, §18.3).
- [Create a certificate for package signing](https://learn.microsoft.com/windows/msix/package/create-certificate-package-signing) — the self-signed *test* certificate vs a real code-signing certificate (§18.3).
- [Sign your app (Android)](https://developer.android.com/studio/publish/app-signing) — the keystore a release APK/AAB is signed with (§18.2).
- [IANA time zone database](https://www.iana.org/time-zones) — the zone/offset/DST table a user-chosen time zone projects through (§19.3).
- [`package:timezone`](https://pub.dev/packages/timezone) — the IANA database and zone-aware `TZDateTime` (BSD-2-Clause); core `DateTime` carries no zone table, and `toLocal()` only gives the device's zone (§19.3).
- [`flutter_timezone`](https://pub.dev/packages/flutter_timezone) — reads the *device's* own zone for the display-time-zone default (Apache-2.0, §19.2).

---
[Home](Home) · [README](https://github.com/taybiz/dart-flutter-bible)
