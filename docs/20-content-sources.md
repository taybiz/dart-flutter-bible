# 20. Content Sources & User Imports

§16 makes an app carry its own identity — its icon, name and theme. It carries **no content**. Content is what a user brings: a privately held or licensed Bible, a deck of their own material, a licensed song pack. The app ships a *source* to import from and nothing else; a user takes zero, one or many items from it. This section is that contract; it is the §15 hardware pattern (a capability behind a port, faked in the gate) applied to *content*.

**The rule: the app ships no content of its own — it ships a source and imports zero or more items — and user content arrives through one of two channels: a local file the user opens, or a remote source the user authenticates to with their own credential.**

### 20.1 The app ships no content

- **Nothing is bundled.** The shipped asset tree holds no content items and the build copies none in; the app carries no pack, deck or library of its own. A distributed app's content is entirely what the user imports.
- **An app MAY ship a default *source*** — a registered repository or shelf it can list — never default *content*. The source is a pointer to where items live, not the items themselves.
- **There is no "bundled" flag.** A flag saying which items ship inside the app describes a thing that does not exist; imported content is the only content, so a marker for it is noise. Presence is a property of the import, not of the build.

### 20.2 Two channels: a file, or a source the user authenticates to

- **A local file.** The user exports their content as a file or archive and opens it through the OS share sheet or file picker. No network, no credential — the honest path for licensed content, which cannot be redistributed anyway, so the user bringing the bytes is exactly right.
- **A remote source.** The user points the app at a URL carrying a manifest, and the app fetches it over HTTPS with a credential *the user supplies*.
- Every app that imports content supports the local file first; the remote source is built on the same import contract, never beside it.

### 20.3 The credential is the USER's, and it lives in the platform keystore

The source belongs to the user, so the credential that opens it does too.

- **Never a developer or estate credential.** The app never ships a token for content, and never asks a user to trust one.
- **It lives in the platform secure store** — the Android Keystore / iOS Keychain, reached through a secret-store adapter (`flutter_secure_storage`) — never `shared_preferences`, never a config file, never a URL, never git. This is §13.8 ("secrets never in config files → env vars or platform secret stores") applied on the device.
- **It is sent only as an `Authorization` header**, over HTTPS. **SSH is not a device mechanism** — a phone carries no key management worth the name, so a remote source is an HTTPS endpoint, never `git@` over SSH. (A machine pulling *our* code is the other case, and it is keys-only; that is an estate concern, not this one.)

### 20.4 The source is a manifest plus a directory of files

Any source — a file or an HTTPS endpoint — has the same shape, so one reader covers both.

- **A manifest** at a known path in the source: `{spec, version, items: [...]}`, each item `{id, path, name, version, digest, description, license, attribution, sourceUrl}`. `spec` names the content kind so a source of the wrong kind is refused by name, not by a parse crash.
- **A directory of files**, one per item, addressed by the item's `path`.
- **A digest per ITEM**, computed over the item's own files (sorted by relative path, `<relpath>\n<sha256 of bytes>\n` joined and hashed, prefixed `sha256:`). The digest is the app's own recipe, pinned so a producer and the app can prove they hash the same bytes — an update then names the item that changed rather than crying wolf about a source where a README moved.
- **The manifest is DERIVED, never hand-edited** — a tool regenerates it from the content. A hand-maintained manifest is a second truth (§1.3).
- **Import only the items the user selects, and record per item.** A source the user did not take must never read as held (the deck-store bug this rule exists to prevent), so records merge per item, never per source, and each keeps the resolved revision plus the item's digest.

### 20.5 It lands in app-support; nothing is written back into the app

- **Imported content is written to app-support**; the shipped asset tree is read-only at runtime and holds no content to overwrite. A downloaded item is never written into `assets/`.
- **Presence is "imported"** — there is no bundled set to union with. An item is present exactly when the user took it.
- **The empty case is a real case.** An app with nothing imported yet shows how to import — it does not fall over, and it does not ship a filler item to avoid the empty state.

### 20.6 Offline-first: the import is the only network moment

Content is local once taken; the network is a delivery detail, not a runtime dependency. An app opens on its reading surface, so the **launch path is part of that surface**: a service call fired at start IS a network call on the read surface, and it is a doctrine violation.

- **No network on the reading/playing surface, ever.** An import or an update is the only moment the app opens the network, and it must never creep onto the surface that consumes the content — which includes `main()` and everything that runs up to the first frame. An app with no internet opens, lists what it holds and plays exactly as it does online; a network failure may cost content, never the app.
- **An update check** runs **only from an explicit control** the user presses — **never at start, never on resume** — **only with a network**, is **silent (not an error) when offline**, uses **no timer, no background poll, no push**, and applies **only on the user's confirmation**.

### 20.7 The source is an adapter behind a domain port

Content import is a capability, so it obeys §15's shape: a port in the domain, adapters outside it.

- **Define the port in the domain** (list a source, import the selected items, check for updates, apply one update, remove an item). The transports — a local-file source, an HTTPS source — are adapters.
- **At least two adapters and a contract suite over a fake** (the at-least-two rule, §3): a local-file adapter and a network adapter, both driven by the same contract suite, with the network faked in the gate and the real fetch a manual/opt-in test.
- **One contract, one reader.** An imported item is openable through the *same* port however it arrived — never a second parser per source. The host is behind the seam, so a git host (Gitea, GitHub, another) is one adapter and a plain file another; a later host is an adapter, not a rewrite.

### 20.8 Never redistribute; disclose what the item is

- **The app never redistributes licensed content.** Import is a user-authenticated fetch or a user-supplied file, nothing else — that is what makes licensed content legal to bring in at all.
- **Each item's licence and attribution are carried in the manifest and shown on the surface** (§17 surface rules): a source declares who made the item and under what terms, and the app repeats that rather than claiming content it does not own.

### 20.9 A source is data, not a codebase

- **A source repo is static content** — the items, their manifest, a `NOTICE` and a `README`. It carries **no executable code**: no build script, no generator, no shell. Nothing inside it runs; it is content a person can read and a tool can assemble.
- **The assembler and validator live with the consumer core**, as a tool/CLI beside the domain that defines the format — dogfooding the same reader and the same digest recipe the app uses. A generator checked into the content repo is a **second writer** of the format, which is exactly the drift the one-manifest rule exists to prevent.

### 20.10 What a gate can check, and what stays in review

The checkable half earns a test (§2.8): a manifest parse and a digest round-trip against a **checked-in fixture the app did not produce**; a test that the app ships **no** content items (no item files under `assets/`) and that presence is imported-only, with the empty state rendering; and a grep-style refusal of a token held anywhere but the secret-store adapter. The register half — is the credential in the keystore, is the licence shown, is the network off the play surface — stays in review (§10.32).

---
