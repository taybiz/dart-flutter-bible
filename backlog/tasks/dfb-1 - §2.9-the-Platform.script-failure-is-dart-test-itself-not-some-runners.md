---
id: DFB-1
title: '§2.9: the Platform.script failure is dart test itself, not "some runners"'
status: To Do
assignee: []
created_date: '2026-12-20T05:59:02Z'
updated_date: '2026-12-20T05:59:14Z'
labels: []
dependencies: []
type: docs
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
§2.9 attributes the `Platform.script` failure to "some runners (`dart test`)" — it is
the gate's own runner, unconditionally.

**Rule as written.** `docs/02-toolchain.md` §2.9, both in the note list and in the
`workspaceRoot()` sample comment: *"Under some runners (`dart test`) `Platform.script`
points at the runner's kernel snapshot in a scratch dir, so a graph built from it is empty
and every rule passes vacuously (verified)."* The matching line in `docs/00-compact.md`
reads: *"NEVER Platform.script — kernel dir -> empty graph -> vacuously green."*

**Measured 2026-12-20** (Dart SDK 3.13.7, this box), a throwaway package whose only test
prints both values, run with a bare `dart test`:

```
PLATFORM_SCRIPT=file:///home/installer/.hermes/cache/scratch/dart_test.YRNFHK/kernel.AFMAHM/test.dart_1.dill
CWD=/home/installer/.hermes/cache/scratch/psprobe
```

**Why the hedge is wrong.** `dart test` is not one runner among several — §2.1 names
`dart test` as the Tests row, and §2.8 makes the boundary test a `dart test` test, so the
scratch-kernel path is what the gate's own runner always gives. "Some runners" reads as a
rare edge case a reader may not hit; the reader hits it every time.

**Proposed wording.** State it flatly and keep the remedy as it stands, e.g. *"Under
`dart test` — the gate's own runner — `Platform.script` points at the runner's kernel
snapshot in a scratch dir …"*. No behavioural change: the `Directory.current` + walk-up
helper §2.9 already prescribes is correct and stays (CWD is the package dir, as measured
above).

Found while auditing the estate's `dart_arch_test` usage against §2.9 (2026-12-20); no
consumer repo needs a change for this one.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 §2.9's note and the workspaceRoot() sample comment no longer hedge the Platform.script failure as runner-dependent
- [ ] #2 the sentence still prescribes Directory.current + walk-up as the reliable root for Collector.buildGraph
- [ ] #3 docs/00-compact.md's matching line is re-read and reconciled in the same change, and the bible's own example/ suite stays green under dart test
<!-- AC:END -->
