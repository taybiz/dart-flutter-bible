# 2. Toolchain & SDK

| Thing | Doctrine |
|---|---|
| Dart SDK | a **floor, never a pin** — our baseline is `sdk: '>=3.12.0 <4.0.0'`, and a member MAY declare a higher floor when its dependencies or toolchain require it |
| Package manager | pub (Dart 3.5+ **pub workspaces**) |
| Monorepo | Native **pub workspaces** (`workspace:` + `resolution: workspace`); **melos required** — the canonical script contract (`melos run` = the CI/agent entry point) |
| Formatter | `dart format` only |
| Analyzer | `dart analyze` — **zero diagnostics of any severity** (errors, warnings, infos) before any commit; gate = `dart analyze --fatal-infos --fatal-warnings` (§2 "Analyzer: zero tolerance") |
| Docs | Terse `///` on declarations and their public members (1–2 lines, what+why) — **never as a file header** — dartdoc/pub.dev-ready |
| Tests | `dart test` |
| Dependencies | every declared dependency labelled inline with its SPDX license; permissive-only unless a recorded decision (§14) |
| Line endings | a `.gitattributes` in every repo — **LF by default** (`* text=auto eol=lf`), CRLF only where the platform requires it (`*.bat`/`*.cmd`/`*.ps1`, plus a native Windows app's own files) (§2.11) |

**The Dart SDK constraint is a floor, not a pin.** Every package declares one — an unconstrained `sdk:` is a repo that will one day resolve against a language version nobody ever tested. But the number is *that repo's own answer to its own dependencies*, never a house version to defend:

- **Raise it freely.** A pub workspace resolves **once** for all its members, so a single dependency's `sdk:` constraint sets the floor for everyone. Declaring the higher number is the correct response; pinning the member back and shipping a lockfile that does not resolve is not.
- **Never lower it to match this page.** The baseline above says where the estate builds today — it moves as the SDK moves, and a repo sitting *above* it is conformant, not deviant. A repo *below* it is a question, not a verdict: 3.12 is a norm, not a gate.
- **A raised floor is not a deviation.** It is a fact about the dependency graph, so it belongs in the `pubspec.yaml` (and in the `CHANGELOG.md` if it moved) — **not** in `DEVIATIONS.md`, and never a thing to argue about (§1.3).

### 2.1 Melos: the canonical script contract (required)

Melos is **required** — not because it orchestrates packages (it doesn't; `dart_arch_test` enforces boundaries, §2.9), but because it is the repo's single, canonical **script contract** that CI, agents, and humans all call identically. Every repo — workspace (Topology A/B) or single package (Topology C) — declares its tasks in one `melos:` block, and `melos run <task>` is *the* entry point.

In an agent-run world it earns this place because:
- **One command, one behavior.** `melos run analyze` / `melos run test` behave identically in CI and locally. CI stops carrying a bespoke shell line; an agent stops reconstructing per-package invocations from scratch.
- **Per-package correctness for free.** `exec.command` runs each member with its own cwd and package filter — exactly what a hand-rolled `dart run` loop over packages gets wrong (wrong cwd, wrong order, drifted from CI).
- **Ordering that must hold.** Codegen-before-analyze (drift's `build_runner`), clean-before-build, publish order — scripted once, so a green CI is not a lucky ordering.
- **Script-rot detection.** CI calls `melos run analyze`; a script that rots fails the build instead of quietly drifting.
- **Release flow.** `melos version` / `melos publish` give a deterministic changelog/tag/publish pipeline, single-package topologies included (§3.3).

What melos is **not**: the orchestrator. It enforces no boundary direction — that is `dart_arch_test`'s job (§2.9). The `melos.yaml` file is a leftover from an older setup: it was deleted in **melos 7.0.0** in favor of the root `pubspec.yaml`, so a repo still carrying one is on 6.x or earlier and should be migrated. Config lives in the **root `pubspec.yaml`** under a `melos:` key.

Because the `melos:` block is the *only* place a build step is defined, those scripts **are** our CI/CD: the gate and the release run from them, never from a hosted service (§2.10).

Root `pubspec.yaml`:

```yaml
name: my_workspace
publish_to: none
environment:
  sdk: '>=3.12.0 <4.0.0'  # a floor, not a pin — raise it freely when a dependency needs it
workspace:
  - packages/thing_domain
  - packages/thing_usecases
  - packages/thing_datasource_drift
  - packages/thing_datasource_sembast
  - apps/thing_flutter
dev_dependencies:
  melos: ^8.8.0

melos:
  scripts:
    # Bare string = one command, once, in the workspace root.
    analyze: dart analyze --fatal-infos --fatal-warnings
    # `exec` = one run per package. Since melos 8 the command is `exec.command`.
    test:
      exec:
        command: dart test
        concurrency: 1
      packageFilters:
        dirExists: test
```

Each package `pubspec.yaml`:

```yaml
name: thing_domain
environment:
  sdk: '>=3.12.0 <4.0.0'  # a floor, not a pin — raise it freely when a dependency needs it
resolution: workspace
```

Notes:
- The `workspace:` list is explicit — globs are not supported yet; list every package.
- `melos bootstrap` links local packages without `pubspec_overrides.yaml` (workspaces replaced that mechanism).
- Scripts live in the `melos:` key; run with `melos run <name>`. Since melos 8 the per-package form is **`exec.command:`** (the old `run:` + `exec:` split is a config error).
- Pin `^8.8.0`: 8.0.0 shipped with no `melos analyze` command (restored 8.1.0, tightened to `--fatal-infos` in 8.2.0). The analyze gate is spelled out as a script rather than trusting the bare command for exactly this reason.
- **Melos enforces no boundary rules.** Dependency direction is the responsibility of a `dart_arch_test` architecture test (below) — never a melos script.

**A field guide to the scripts that earn their keep.** Now that the `melos:` block is the contract, start with these — they are the ones that actually repay the setup. The meta-script is the point: `melos run verify` alone is local/CI parity — same command, same ordering, same exit codes.

Single-package repo (`useRootAsPackage: true` — Topology C):

```yaml
melos:
  useRootAsPackage: true
  scripts:
    # Codegen must run before the gates: a fresh checkout isn't analyzable until
    # drift's build_runner (the sanctioned builder, §7) has generated the row classes.
    gen:
      run: dart run build_runner build --delete-conflicting-outputs
    analyze:
      run: dart analyze --fatal-infos --fatal-warnings
    test:
      run: dart test
    # CI gate that the tree is formatted (doctrine: dart format is the only formatter).
    format:check:
      run: dart format --output=none --set-exit-if-changed .
    # One-command parity check — gen -> format -> analyze -> test, in that order.
    verify:
      run: |
        dart format --output=none --set-exit-if-changed .
        dart analyze --fatal-infos --fatal-warnings
        dart test
```

Multi-package workspace (Topology A/B): the same tasks fan out per member, so each package runs with its own cwd and package filter — exactly what a hand-rolled loop over packages gets wrong:

```yaml
melos:
  scripts:
    analyze:
      exec:
        command: dart analyze --fatal-infos --fatal-warnings
      packageFilters:
        ignore: [example]
    test:
      exec:
        command: dart test
      packageFilters:
        dirExists: test
```

CI calls these (`dart run melos run verify`, or `analyze` + `test` as separate steps), never raw per-package commands, so the documented ordering and flags *are* the build. Don't script what melos already does natively: `melos bootstrap` (link member packages), `melos clean`, and for a published package the release flow `melos version` / `melos publish`. `exec.command` is the per-package form since melos 8.0.0; see `example/bible_samples` for a live, CI-tested `melos:` block.

### 2.2 Analyzer: zero tolerance

"Clean" means **zero diagnostics — errors, warnings, and infos alike.** A report of
"zero errors, only warnings/infos remain" is not a pass; it is a failing state with a
known cause. There is no such thing as a harmless analyzer finding, and a run that
reports a pass while any diagnostic remains has not passed.

- **The gate is the fatal flags, not plain analyze.** Plain `dart analyze` exits 0 on
  infos alone, so it can't be trusted as a gate. Run `dart analyze --fatal-infos
  --fatal-warnings` in CI and in any melos script you run — every diagnostic of any severity
  becomes a non-zero exit.
- **TODOs are diagnostics, not exceptions.** Map `todo` to `error` in
  `analysis_options.yaml` (`analyzer: errors: todo: error`), so a TODO comment is a
  compile error. Deferred work goes in the project roadmap doc, never in a code
  comment. No TODO reaches merged or released code.
- **Suppression is per-line or nothing.** A rule that genuinely doesn't apply gets
  `// ignore: <rule_code>` on the offending line (with a reason when the intent isn't
  obvious). Never `// ignore_for_file:`, and no rule disabled in `analysis_options.yaml`.
  When a lint fires everywhere, treat the code as the wrong part, not the lint.

- **A private field *can* take a named initializing formal — test before you suppress.**
  `prefer_initializing_formals` fires on `C({required T thing}) : _thing = thing`, which reads
  like the only shape available when the field must stay private; it is not.
  `C({required this._thing})` is legal, keeps `_thing` private, and exposes the **public** name
  at the call site — callers still write `thing:`, so the API does not change. Measured on a
  throwaway package (Dart 3.13.7): `const A({required this._x})` with `A(x: 1)` from another
  library compiles, `dart analyze` reports nothing, and `_x` stays private. The lint's own
  suggestion is therefore the fix, and an `// ignore:` on that shape is a suppression whose
  stated reason is false.

### 2.3 A Dart shop — Dart tooling, always

We are a Dart shop — **always**. Structural changes to `.dart` files are made with Dart tooling (`dart format`, targeted edits, or a small `dart run` script), and a Dart repo's **own tooling is Dart**: an icon generator, a pack assembler, a validator, a fixture builder — each is a `dart run` tool. **Python is never a tool in a Dart repo**, for any job, over files of any kind. (Shell stays for what shell is for: the `melos` scripts and thin build glue.) This is non-negotiable and applies to agent workflows too.

**Scope, and one deliberate exception.** The rule binds the estate's **Dart/Flutter repos**; a repo that is not a Dart project — the `infra` ops repo — keeps whatever tooling it likes, and Python is fine there. And the **Dagger CI module is the exception** that shows the rule is about the repo's *own* tooling, not a blanket language ban: Dagger supports Python well and a Dart-only run was tried and came out merely adequate, so the module stays Python. In a world where Python exists and Dagger supports it, that is the right tool for the CI engine's own module. `melos run verify` is still the gate (§2.10); Dagger only wraps it.

### 2.4 Docs: terse, always — and never a file header

Public **declarations and their members** — classes, enums, extension types, top-level functions, and the public methods/fields on them — get a terse `///` doc comment (**at least one line, never more than two**). Say *what* it is and *why* it exists; never restate the implementation. This is a hard requirement: pub.dev scores on doc coverage (`public_member_api_docs`) and every dartdoc-style generator needs real comments to produce anything useful.

`///` is for **declarations only — never for files.** A doc comment as the first line of a file attaches to the unnamed library, which the analyzer flags as a dangling library doc unless you add a `library;` directive it can hang on. We don't write per-file `library;` directives — they exist only in barrel files (§"Barrel files"), which are deliberate *library* documentation. For ordinary files:

- Notes about the file as a whole (license, attribution, a comment explaining a non-obvious design choice) go in a normal `//` comment, not `///`.
- If the file contains exactly one public declaration, the first-line `///` belongs **on that declaration**, below the imports — not floating at the top of the file.
- Adding a `library;` directive just to satisfy a file-level `///` is a violation.

- **Use cases are the priority.** Every `*UseCase` documents what it does and what it returns.
- Enforce it: enable `public_member_api_docs` in `analysis_options.yaml`; keep `dart analyze` clean.

### 2.5 Dart parameter style

**Named parameters, always** — with exactly three exceptions: a single positional parameter named `ref`, `message`, or `value`. **Flutter widgets follow Flutter's own conventions** (framework-mandated named params, positional `child`/`key`-style usage, etc.), not these rules.

### 2.6 Barrel files: one public door per package

Each package exposes **exactly one public entry point**: `lib/<package_name>.dart`, a hand-written barrel that re-exports the public API from `lib/src/`. Everything else under `lib/` is private.

- Consumers import the barrel only — **never** `package:thing/src/...` paths. `src/` is an implementation detail.
- Barrels are **hand-maintained** (part of the one-class-per-file discipline): one export line per public class. No codegen, no wildcard exports.
- What's exported *is* the public API: nothing gets into the barrel until it's deliberate. Private-by-default beats doc-marking later.
- Publishing assumes this: the barrel is the contract a package ships. It is hand-written doctrine; nothing generates it.

### 2.7 Code placement: tests first, `example/` only for packages

Know what we build: **cores** (pure-Dart libraries), **packages** (published to pub.dev), **CLIs**, **TUIs**, **GUIs** (Flutter). Where example code lives depends on the deliverable:

- **Tests are the default home for all example code** — fully exercised and documented there. If it compiles and demonstrates something, it belongs in a test before anywhere else.
- **`example/` is a package deliverable.** pub.dev builds its Example tab from an `example/` directory — singular, per the [package layout](https://dart.dev/tools/pub/package-layout) convention (`example/README.md`, `example/example.dart` or `example/lib/main.dart`). So published packages get a real, gate-tested `example/`; `examples/` (plural) is not the pub.dev convention. Non-published deliverables (cores, CLIs, TUIs, GUIs) skip it unless there's a genuine need — e.g., a core ships a small facade example so GUI implementers can see the seam wired. Otherwise: tests.
- **Example code does not go in READMEs or prose documentation**, with the very smallest exceptions (a one-line command, a filename). The doctrine docs themselves may carry small illustrative snippets — tight, not piles — but anything that must compile and stay true is a test or `example/`. What a README carries at all is its own contract: §1.6.

See `example/` (`bible_samples`) for the gate-tested reference.

### 2.8 Enforcement: lint vs. review

Not every rule in this bible can be automated. Know which is which:

**Lint-enforced (self-enforcing — `dart analyze` is the gate):**
- `public_member_api_docs` — missing `///` on any public declaration or member fails the build. It does *not* require file-level docs — we're stricter than pub.dev on where docs are required (declarations), and we ban them where they don't belong (file headers).
- `implementation_imports` — cross-package `package:thing/src/...` imports fail. Already on by default via `package:lints/recommended`.

**Test-enforced (self-enforcing — `dart test` is the gate):**
- Package-boundary direction + cycle-freedom — a `dart_arch_test` `test()` (§2.9) asserts inward direction over the **resolved import graph** (package-aware; the glob DSL is package-name-blind) and workspace-wide cycle-freedom. Expressed as a test so `dart test` already runs it; no separate gate to remember.
- No hosted CI — a `test()` asserts `.github/workflows/` carries no workflow file: the pipeline is melos scripts (§2.10), never a GitHub Actions job. Adding one fails the build instead of silently forking the gate.
- README claims — a README that names paths, links, melos scripts or the package name is checkable (§1.6). A small gate reads the README as data and resolves each claim: the referenced files exist, the `melos run <task>` names are in the `melos:` block, the title's package is the `name:` in `pubspec.yaml`. The artifact is the README; the authority is the filesystem, the `melos:` block and the pubspec. This is the only automated defence against README rot, and it is a short test.

**Review-enforced (no automated check exists — don't invent one):**
- Cargo/business params — that's intent, not syntax. No rule can tell a container from a cohesive value object.
- Barrel freshness — nothing catches a stale barrel or a class added to `src/` without an export (analyzer plugin rules read `import` only, never the hand-written `export` list). Review or a barrel-freshness check in the arch test catches it.

The review checklist (§10) is the gate for the second group.

### 2.9 Package-boundary rules: `dart_arch_test`, not melos (and not `import_rules`)

Dependencies point inward (§1, the four laws) — that is a *package-boundary* rule, and it is enforced as an **architecture test with `dart_arch_test`**: a plain `test()` that runs in CI with everything else. Melos enforces no boundaries, and the **`import_rules`** analyzer plugin falls down on pub workspaces (it reads `import` directives only, does not reliably visit workspace-member packages, and ships defaulting to `info` severity) — it is at most an optional as-you-type nicety, never the gate.

Build the **resolved import graph** once per suite, then assert boundary direction on `package:` URIs:

```dart
// test/architecture_test.dart
import 'dart:io';

import 'package:dart_arch_test/dart_arch_test.dart';
import 'package:path/path.dart' as p;
import 'package:test/test.dart';

/// Package-aware boundary check. Every dependency of a library whose URI starts
/// with [innerPrefix] must start with one of [allowed] (else fail).
void checkBoundary(DependencyGraph g, String innerPrefix, Set<String> allowed) {
  final violations = <String>[];
  for (final caller in Collector.allLibraries(g)) {
    if (!caller.startsWith(innerPrefix)) continue;
    for (final dep in Collector.dependenciesOf(g, caller)) {
      if (dep.startsWith('dart:')) continue;
      if (!allowed.any(dep.startsWith)) violations.add('$caller -> $dep');
    }
  }
  if (violations.isNotEmpty) fail(violations.join('\n'));
}

/// The workspace root — the nearest ancestor of CWD whose pubspec.yaml declares
/// `workspace:`; for a standalone package (bible_samples) it is that package.
/// Reliable under `dart test` (CWD = package dir). Do not use Platform.script.
String workspaceRoot() {
  var dir = Directory.current;
  while (true) {
    final pubspec = File(p.join(dir.path, 'pubspec.yaml'));
    if (pubspec.existsSync()) {
      final text = pubspec.readAsStringSync();
      if (RegExp(r'^workspace:', multiLine: true).hasMatch(text)) {
        return dir.path; // found the workspace root
      }
      if (!RegExp(r'^resolution:\s*workspace', multiLine: true).hasMatch(text)) {
        return dir.path; // standalone package — no workspace
      }
      // else: a workspace member (resolution: workspace) — keep walking up.
    }
    final parent = dir.parent;
    if (parent.path == dir.path) return dir.path;
    dir = parent;
  }
}

void main() {
  late DependencyGraph graph;

  setUpAll(() async {
    // Point at the workspace root (the nearest ancestor whose pubspec.yaml has
    // `workspace:`). Never derive the root from Platform.script — under `dart
    // test`, the gate's own runner, it points at the runner's kernel snapshot in
    // a scratch dir, so the graph comes back empty and every rule passes
    // vacuously. Directory.current + walk-up is reliable.
    graph = await Collector.buildGraph(workspaceRoot());
  });

  test('domain reaches only itself + its sanctioned deps', () {
    checkBoundary(graph, 'package:thing_domain/',
        {'package:thing_domain/', 'package:fpdart/', 'package:equatable/'});
  });

  test('usecases never see a datasource', () {
    checkBoundary(graph, 'package:thing_usecases/',
        {'package:thing_usecases/', 'package:thing_domain/', 'package:fpdart/'});
  });

  test('no import cycles anywhere', () {
    shouldBeFreeOfCycles(allFiles(), graph);
  });
}
```

Notes (verified against a two-package pub workspace):
- **`Collector.buildGraph` resolves the full import graph across the whole workspace** — real analyzer resolution keyed by canonical `package:` URIs. Point it at the workspace root and it sees every member package. This is what substring/folder heuristics (and `import_rules` in practice) cannot do.
- **The glob DSL is package-name-blind — do not use it for package boundaries.** `dart_arch_test` strips the `package:<name>/` prefix before matching, so whole-package patterns (`filesMatching('thing_domain/**')`, `defineOnion`/`defineLayers` keyed on package names) match **nothing** in a multi-package workspace, and a cross-package violation that should fail passes unnoticed. Write **plain assertions over `package:` URIs** (the `checkBoundary` helper above) for direction. `filesMatching('**')` / `allFiles()` still match everything, so workspace-wide cycle checks work.
- **Root resolution: use `Directory.current` + walk-up, never `Platform.script`.** Under `dart test` `Platform.script` points at the runner's kernel snapshot in a scratch dir (`…/dart_test.<id>/kernel.<id>/test.dart_1.dill`, measured on 3.13.7), so a graph built from it is empty and every rule passes vacuously. This is **not** "some runners": `dart test` is the Tests row (§2.1) and §2.8 makes the boundary test one, so it is the case the gate *always* runs in — hedging it invites a reader to assume they are in a safe case that does not exist. The `workspaceRoot()` helper walks up from CWD to the `workspace:` pubspec. See the live test in `example/test/architecture_test.dart` for the working pattern.
- `shouldBeFreeOfCycles(allFiles(), graph)` is the cycle gate; it is workspace-wide and reliable.
- It is **self-enforcing by construction**: a real test, no config files, no codegen — CI already runs it with `dart test`.
- Keep fine-grained structural conventions (naming, `///` docs, sealed/base, param shape) in the **analyze lint gate** — do **not** re-encode them as a second arch-test layer (D.R.Y., §1). The arch test owns *direction*; lints own *shape*.

### 2.10 CI/CD is the melos scripts — never GitHub Actions

**No hosted CI service. This is a hard rule.** GitHub is our **source host and pull-request review surface, nothing more** — it does not build, test, gate, or release our code, and a repo ships no `.github/workflows/` job that does. A hosted runner's green check is not our build; a script we run ourselves is. (Throughout this bible, "CI" means *this* pipeline — the gate we run — never a hosted service.)

The pipeline **is** the `melos:` script contract (§2.1). `melos run verify` (gen → format → analyze → test) is the gate; `melos version` / `melos publish` are the release. Whoever runs it — a human at the keyboard, an agent session, or the estate's own runner — runs the *same* scripts, so there is exactly one definition of "the build" and no hosted second copy to drift from.

**Recommended execution engine: Dagger.** Wrap the melos scripts in a Dagger pipeline — this repo (dart-flutter-bible) ships the reference module at `.dagger/modules/dart_flutter_bible` (a `dagger.toml` workspace at the root; `dagger call verify`), whose functions mount the example package into a Dart container — the estate pub mirror pinned as `PUB_HOSTED_URL`, a `pub-cache` volume mounted — and run `melos run verify`; the same module carries the Flutter image and a `build-web` function for repos with a Flutter app. A consumer repo copies that shape into its own `.dagger/modules/<repo>` (Dagger 1.x: one `dagger.toml` workspace, one Python module per repo) and never invents a second pipeline — and the gate is byte-for-byte reproducible on any box with a container engine: local, agent, or estate runner. Dagger is a **recommendation, not a requirement**; the requirement is that the pipeline is melos scripts invoked *outside* a hosted CI service. Until a Dagger module exists, `melos run verify` run locally is the whole gate.

Three consequences, stated plainly:
- **No CI YAML, and no `on: push`.** There is no trigger to reason about and no step that runs only "in CI" — a step nobody runs locally is a step nobody can trust. Anything that must happen on a change is a melos script, invoked by whatever lands the change.
- **Publishing is ours too — and it rides the ship flow.** Nothing ships from a hosted action — not an artifact, not a docs site. Generated output is shipped **as code**: it is rendered by a script into the repo, committed, and gated for freshness (a golden image, a generated lockfile, a rendered manual). The publish is a step of the get-and-ship flow — whoever gets the change and ships it runs the publish then — **never a scheduled or cron publisher**.
- **The rule is self-enforcing.** A test asserts `.github/workflows/` carries no workflow file (§2.8): the pipeline cannot fork into a hosted job by accident, because the same `dart test` that would have run it instead fails on it.

### 2.11 Line endings are pinned in the repo, not the box

Every repo — **any git-based project**, not only Dart ones — carries a **`.gitattributes`**. Line endings then belong to the **repository**, not to whichever machine checked it out, so the bytes are identical on every box.

**House style is LF, everywhere.** The file states that default and then opts CRLF in only where the platform genuinely requires it — never the reverse:

```
* text=auto eol=lf
*.bat text eol=crlf
*.cmd text eol=crlf
*.ps1 text eol=crlf
```

**The files are not identical repo to repo, and should not be.** Those three lines are the *floor*, not a fixture to copy verbatim. Windows shell scripts (`.bat`/`.cmd`/`.ps1`) always need CRLF; a **native Windows app** may need more — its `.sln`/`.vcxproj`, `.rc`, `.manifest`, or whatever its toolchain mangles LF on. Add those as the project actually needs them, and no further: a blanket `* text=auto eol=crlf` throws away the LF house style for the many files that never cared. Be reasonable — force neither LF onto a file a Windows tool corrupts, nor CRLF onto a file that has no business with it.

Why this is not optional: a Windows dev or agent box runs `core.autocrlf=true` by default. With **no** `.gitattributes`, git checks every LF blob out as **CRLF**, and any checked-in *generated* file then reports a **phantom diff** — a file git calls modified while `git diff` shows nothing — after every single build. Worse, a byte-for-byte freshness gate reads the machine instead of the code: a generated golden image (§6) goes red because the checkout used CRLF and the renderer wrote LF. The pin moves that from "works on my box" to a property of the repo. When a repo already holds CRLF blobs, correct it once with `git add --renormalize .` in the same commit that adds the file.

---

### 2.12 Pub resolution: the estate mirror, never pub.dev

Every committed `pubspec.lock` resolves its hosted packages from the **estate pub mirror**,
`https://pub.lab.taybiz.com` (`PUB_HOSTED_URL`; phase 4 of the estate's artifact mirrors) — **not**
`https://pub.dev`.

A lock records the host each package resolved from, so a resolve on a box with `PUB_HOSTED_URL` set
writes the mirror url for every hosted entry — and *that* is the url the repository ships. A
committed lock naming `pub.dev` is drift: it was resolved on a box where the mirror was not set, and
it points the estate's own builds back at the public host the mirror exists to remove.

**Why the old "portability" argument does not hold.** The reverse was once argued — a committed lock
must name `pub.dev`, or a lane without the mirror cannot resolve (charstrata's CS-32). That premise
is dead: the pipeline is **not a hosted service** (§2.10). The only consumers of a committed lock are
our own boxes — the estate's runner included — and every one of them resolves through the mirror.
There is no external runner on `pub.dev` to break. (Supersedes CS-32, reversed 2026-12-22.)

**Enforced per repo.** A test reads the committed lock (`git show HEAD:pubspec.lock`) and fails if any
hosted `url:` is not `https://pub.lab.taybiz.com`, or if `pub.dev` appears at all — the shape
charstrata's `workspace_lock_test.dart` already carries, with the host flipped. Reading HEAD, not the
working copy, keeps a gate green through a normal local resolve loop.

---
