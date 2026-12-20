# AGENTS.md — instructions for agents working in this repo

Dart/Flutter project, Topology C (single-package repo). Conforms to the
[Dart/Flutter Bible](https://github.com/taybiz/dart-flutter-bible) — everything
below is this repo's local wiring only — deliberate divergences live in their own
`DEVIATIONS.md` (created with the first one, never kept empty); the doctrine is linked,
not restated (bible §1.3 D.R.Y.).

## Reading order

- Read the bible compact blob first: `docs/00-compact.md` (link or vendored copy).
- Topology C specifics: bible §3.3 (a single package is still a melos workspace root).
- Shipping **no adapter** (a pure library whose storage is the consumer's): bible §3.6 — the at-least-two-adapter rule does not bind this package, so it is **not** a deviation.
- If this file contradicts the bible, the bible wins until changed by proposal.

## Layout (Topology C)

`<thing_package>/` — a single package that **is** the workspace root. No
`workspace:` list, no `melos.yaml`; the `melos:` key lives in this `pubspec.yaml`.
That buys the tool belt: `melos run <task>` (one gate entry point) plus the release
flow (`melos version` → the changelog + tag, `melos publish`).

```yaml
name: <thing_package>
version: 0.1.0
environment:
  sdk: '>=3.12.0 <4.0.0'  # a floor, not a pin — raise it freely when a dependency needs it
dev_dependencies:
  melos: ^8.8.0
melos:
  useRootAsPackage: true
  scripts:
    analyze: dart analyze --fatal-infos --fatal-warnings
    test: dart test
```

Notes: keep publishable metadata (`version`, `repository`, `topics`) on the root
package — being a workspace root changes nothing that ships to pub.dev. `melos bootstrap`
writes `melos_<thing_package>.iml` into the root, so add `*.iml` to `.gitignore`.
Release tag is a plain `vX.Y.Z`, not package-prefixed.

## Deviations

Deliberate divergences from the bible live in this repo's own `DEVIATIONS.md` — a file with
one job: an optional list of *stated and accepted* exceptions, created when the FIRST one
lands and **never kept as an empty stub** — it exists when it has something to say, and does
not exist otherwise (bible §1.3). An entry may or may not be tied to a queue item. Nothing
about deviations is recorded in this file. A deviation is only "deliberate" when the bible
is vague or wrong and this repo must live with the divergence; a **fixable defect** — code
clearly in the wrong — is an item in the repo's queue to fix, never a deviation to accept.

## Ids & handles

Business code names the handle after its entity (`accountHandle`, `deckHandle`); adapters
(DTOs, codecs, document readers/writers) may say `id` — the wire's word. Stored keys keep
their names; one row per id that crosses a boundary:

| Stored key | Business handle |
|---|---|
| `<table.column / JSON key>` | `<entityHandle>` |

Doctrine: bible §1.5. The adapter translates; business code never guesses.

## Housekeeping

- Gate entry point: `dart run melos run <task>` (the gate calls the script contract, never raw commands; no GitHub Actions — bible §2.10).
- Clean before committing: `dart analyze --fatal-infos --fatal-warnings` (**zero
  diagnostics of any severity**), `dart test`.
- Error style is the bible default: `Future<Either<F, T>>`. If this repo deviates, **say so here**.
