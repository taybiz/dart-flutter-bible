# 19. Dates, Times & Time Zones

§1.5 gave identity its rule: an id has one value and three owners, so each layer names it in its own terms. A **moment** has the same shape and one extra trap — a single **instant** every layer can carry, and a **rendering** each reader makes for themselves. Get the instant right and the rendering wrong, and the app tells a user in one zone the date that belongs to another.

**The rule: a moment is stored and carried in UTC, and rendered in a chosen zone — never stored in local time.** A local reading is not data; it is a projection through a zone the reader picked. Store it and the record freezes that choice, while the reader's zone keeps moving.

### 19.1 At rest, the moment is UTC

One value, from the entity out to the store.

- **The entity holds UTC.** A `DateTime` on an entity is the instant and nothing else (`isUtc == true`). `DateTime.now()` returns *local* time, so an instant is captured as `DateTime.now().toUtc()` — and the clock is read through an injected seam (§6), not a static call buried in business code.
- **The store holds UTC.** A drift column is a UTC `DateTime` (or an epoch integer); a document carries an ISO-8601 string with a `Z`, or millis-since-epoch. Never a bare `2026-01-31T09:00` with no `Z` and no offset: that string is every zone at once and none, and two machines read it differently.
- **The wire holds UTC, and the adapter translates.** A codec maps the store's form to and from the UTC instant exactly as the §1.5 key↔handle map maps an id. Business code never parses an offset it did not ask for, and the stored key keeps its own name.

### 19.2 The display zone is an app setting

Rendering is the reader's choice, so it is a **preference** in the sense §13.7 already gives that word — an app setting beside theme and locale, not a config file, not a constant in the code.

- **The app has a display-timezone setting the user can change.** Its default is the device's own zone (the OS zone the app runs on), so an untouched install renders what the user expects — but the default is a *value*, not an assumption the formatter bakes in.
- **Every instant the UI renders goes through that zone**, and the screen names the zone wherever it is not obvious. A bare `14:32` a reader cannot place is a bug, not a style choice.
- **Local rendering is the point.** Storing UTC is what makes this projection honest: the record keeps the instant, and each reader sees their own wall clock. An app that stores UTC but only ever renders UTC has traded one wrong answer for another — the user asked for their own time.

### 19.3 A chosen zone needs a zone table, and Dart ships none

`DateTime.toLocal()` projects through the **device's** zone and nothing else: it cannot show a user a second zone, and on the web the "local" it reports is the browser's. Dart's core library carries no IANA time-zone database, so a zone the *user chooses* is a dependency you bring.

- The requirement is a **zone table plus a zone-aware projection** — a value you build from a stored instant and a zone name like `America/Denver`, not an integer offset added by hand. The estate's picks are `package:timezone` (the IANA database and `TZDateTime`; BSD-2-Clause) for the projection and `flutter_timezone` (Apache-2.0) for reading the device's own zone — both permissive (§14).
- **An instant and a wall-clock reading are different types.** "07:00 every day" — an alarm, a shop's opening hour — is a recurring *time of day*: it carries no offset, and it drifts across DST on purpose. Say which one a field is; a field that is sometimes an instant and sometimes a wall clock is two fields.

### 19.4 What a gate can check, and what stays in review

The checkable half earns a test (§2.8): a store/codec round-trip — write an instant, read it back, assert `isUtc` — catches a layer that quietly dropped the zone, and a grep-style test can refuse a bare `DateTime.now()` in the domain and use-case rings. The register half — is the zone named where it should be, is the default the user's — stays in review (§10.31).

---

---
[Home](Home) · [README](https://github.com/taybiz/dart-flutter-bible)
