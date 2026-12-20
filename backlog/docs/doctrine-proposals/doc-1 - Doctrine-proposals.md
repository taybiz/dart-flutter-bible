---
id: doc-1
title: Doctrine proposals
type: guide
created_date: '2026-11-08T18:34:00Z'
---

# Doctrine proposals

Proposed doctrine changes from consumer repos. This is a queue for proposals that
would amend the bible — the doctrine repo, so changes land by agreement (a PR) and
are *mirrored*, never edited in a consumer's backlog and copied. Read before making
a doctrine change. Terse: one unique, actionable item each.

A fixable defect a consumer uncovers is *not* a ceremony — file it as a task on
this board and it rides the next PR.

## Open proposals

- **Which topologies §2.9's boundary rule binds (raised 2026-12-20).** §2.9's rationale is
  *package*-boundary direction, so it needs at least two packages; but §9.10 makes the
  `dart_arch_test` boundary test bootstrap step 10 for every repo, §00-compact repeats it as
  step 10 of the arc, and §10.1 makes it a standing review line. §3 defines Topology A/B/C
  and never says which one the rule binds — §3.3's own rules for Topology C do not mention
  the boundary test either. The bible says so out loud where it *does* carve out a category
  (§1.2: "A package that publishes no adapter is outside this rule"; §3.6 repeats it), so
  the silence here reads as an oversight rather than a deliberate universal. Consequence: a
  single-package repo is ordered to build a gate whose direction half is vacuous, with no
  sentence saying the cycle-freedom half still binds (the cycle half does: `allFiles()` over
  the resolved graph works standalone — `bible_samples` and `sku_catalog` both ship one).
  **Proposed:** one sentence naming the bound topologies and which half of the gate applies
  where, in §9.10 or in §3.3's rules where the reader meets Topology C. Raised while
  auditing consumer repos against §2.9 (2026-12-20).

