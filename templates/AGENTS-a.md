# AGENTS.md — instructions for agents working in this repo

Dart/Flutter project, Topology A (one workspace repo). Conforms to the
[Dart/Flutter Bible](https://github.com/taybiz/dart-flutter-bible) — everything
below is this repo's local wiring only — deliberate divergences live in their own
`DEVIATIONS.md` (created with the first one, never kept empty); the doctrine is linked,
not restated (bible §1.3 D.R.Y.).

## Reading order

- Read the bible compact blob first: `docs/00-compact.md` (link or vendored copy).
  It is the token-cheap bot ingest for all doctrine rules.
- If this file contradicts the bible, the bible wins until changed by proposal.

## Layout (Topology A)

- `<project>` /: workspace root `pubspec.yaml` (`workspace:` + `melos:` scripts; **no melos.yaml**)
  - `packages/`
    - `<thing>_domain/` — entities, value objects, repository & datasource **contracts**, failures
    - `<thing>_usecases/` — application layer (use cases = the facade)
    - `<thing>_datasource_drift/` — adapter 1 (sqlite via drift)
    - `<thing>_datasource_sembast/` — adapter 2 (file store) *(or in-memory adapter)*
    - `<thing>_datasource_memory/` — adapter 3 (test double + contract verification)
  - `apps/<thing>_flutter/` — UI ring; **the only place exceptions live**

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

- Gate entry point: `melos run <task>` (`analyze`, `test`, …) from the workspace root (no GitHub Actions — bible §2.10).
- Clean before committing: `dart analyze --fatal-infos --fatal-warnings` (**zero
  diagnostics of any severity**), `dart test` (includes the `dart_arch_test` boundary test).
- Error style is the bible default: `Future<Either<F, T>>`. If this repo deviates, **say so here**.
