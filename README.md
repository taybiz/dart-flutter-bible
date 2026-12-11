# Dart/Flutter Bible

*How we build. Not a tutorial collection — this is our standard. If a tutorial, package README, or gut feeling conflicts with this document, the standard wins until it is changed. Standards change by proposal, not by drift: if the toolchain or the team shows a better way, update this document on purpose, and don't let the codebase quietly diverge.*

**Why this exists:** one architecture, one error-handling style, one testing idiom across every project means a developer who has seen one of our repos has seen them all — onboarding is faster, reviews are cheaper, and the bulls-eye keeps business logic testable and portable. This is the manual for how we do that on purpose.

## Contents

| Doc | Section |
|---|---|
| [00 — Compact](docs/00-compact.md) | Bot-only ingest blob — **do not hand-edit**; regenerate from the human docs |
| [01 — Architecture](docs/01-architecture.md) | The bulls-eye, the four laws, the at-least-two-repository-adapter rule |
| [02 — Toolchain](docs/02-toolchain.md) | SDK range, pub workspaces, melos as the script contract, `dart_arch_test` for boundaries |
| [03 — Repository Topology](docs/03-topology.md) | One-workspace repo vs core-repo + UI-repo vs single-package repo; the application layer as facade |
| [04 — Functional Core](docs/04-functional-core.md) | fpdart, typed failures, equatable, no exceptions inside the bulls-eye |
| [05 — Persistence](docs/05-persistence.md) | Drift for sqlite3, sembast for file stores, contract suites, in-memory testing |
| [06 — Testing](docs/06-testing.md) | shouldly "should be" idiom, Given/When/Then, mocktail, layer matrix |
| [07 — Builders & Codegen](docs/07-builders.md) | Avoid, except drift — sealed classes + records over freezed |
| [08 — Flutter Ring](docs/08-flutter-ring.md) | Widgets talk only to use cases; exceptions live here and only here |
| [09 — Bootstrap Checklist](docs/09-bootstrap-checklist.md) | New project, from workspace to green CI |
| [10 — Review Checklist](docs/10-review-checklist.md) | The questions every review answers |
| [11 — Decisions & Roadmap](docs/11-decisions.md) | Settled doctrine (state management, DI, navigation) + roadmap |
| [12 — Sources of Truth](docs/12-sources.md) | Canonical packages and docs |
| [13 — Config & Settings](docs/13-config-and-settings.md) | CLI/TUI config precedence, env, defaults |
| [14 — Licensing & Dependencies](docs/14-licensing.md) | The inline dependency-license rule, the permissive allow-list, copyleft/unknown barred |
| [15 — Hardware & Platform](docs/15-hardware.md) | Cupertino on Apple / Material elsewhere, hardware as an adapter, serial + the mandatory BLE UART path, permissions |
| [16 — App Identity & Distribution](docs/16-identity-and-distribution.md) | Icon set (adaptive + legacy + each target), name, theme; what "shipped" means |
| [17 — Theming](docs/17-theming.md) | One theme, both brightnesses, colour from tokens, type/icons/spacing, dark mode |
| [18 — Packaging & Installers](docs/18-packaging-and-installers.md) | The release artifact per target: MSIX on Windows, signed APK/AAB on Android, signed + scripted |
| [19 — Dates & Times](docs/19-dates-and-times.md) | UTC at rest, a display-timezone app setting, the zone table, instant vs wall-clock |
| [Repo-doc templates](templates/README.md) | Copyable AGENTS/queue/CHANGELOG/README scaffolds per topology |

## Wiki

A rendered copy of these docs lives in the [project wiki](https://github.com/taybiz/dart-flutter-bible/wiki).

The wiki is generated from `docs/` and **shipped as code**: `scripts/sync-wiki.sh --render wiki` writes the pages into `wiki/`, which is committed and gate-checked for freshness. Publishing copies that tree into the GitHub wiki (`scripts/sync-wiki.sh`) — there is no hosted GitHub Action; the pipeline is ours (bible §2.10).

## License

MIT — see [LICENSE](LICENSE).
