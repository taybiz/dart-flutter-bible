# 20. Content Sources & User Imports

§16 makes an app carry its own identity and a bundled default — the content the app ships with. A user also brings content of their own: a privately held or licensed Bible, a deck of their own material, a licensed song pack. The app must be able to take that content — from a file, or from a source the user controls — without ever holding a developer credential, and without redistributing what it does not own. This section is that contract; it is the §15 hardware pattern (a capability behind a port, faked in the gate) applied to *content*.

**The rule: user content arrives through one of two channels — a local file the user opens, or a remote source the user authenticates to with their own credential — and it lands beside the bundled content, never inside it.**

### 20.1 Two channels, and the local file is the floor

An import is the user supplying content the app did not ship.

- **A local file.** The user exports their content as a file or archive and opens it through the OS share sheet or file picker. No network, no credential — this is the honest path for licensed content, which cannot be redistributed anyway, so the user bringing the bytes is exactly right.
- **A remote source.** The user points the app at a URL carrying a manifest, and the app fetches it over HTTPS with a credential *the user supplies*.

Every app that imports content supports the local file first; the remote source is built on top of the same import contract, never beside it.

### 20.2 The credential is the USER's, and it lives in the platform keystore

The source belongs to the user, so the credential that opens it does too.

- **Never a developer or estate credential.** The app never ships a token for its own content, and never asks a user to trust one.
- **It lives in the platform secure store** — the Android Keystore / iOS Keychain, reached through a secret-store adapter (`flutter_secure_storage`) — never `shared_preferences`, never a config file, never a URL, never git. This is §13.8 (\"secrets never in config files → env vars or platform secret stores\") applied on the device.
- **It is sent only as an `Authorization` header**, over HTTPS. **SSH is not a device mechanism** — a phone carries no key management worth the name, so a remote source is an HTTPS endpoint, never `git@` over SSH. (A machine pulling *our* code is the other case, and it is keys-only; that is an estate concern, not this one.)

### 20.3 The source is a manifest plus a directory of files

Any source — a file or an HTTPS endpoint — has the same shape, so one reader covers both.

- **A manifest** at a known path in the source: `{spec, version, items: [...]}`, each item `{id, path, name, version, digest, description, license, attribution, sourceUrl}`. `spec` names the content kind so a source of the wrong kind is refused by name, not by a parse crash.
- **A directory of files**, one per item, addressed by the item's `path`.
- **A digest per ITEM**, computed over the item's own files (sorted by relative path, `<relpath>\n<sha256 of bytes>\n` joined and hashed, prefixed `sha256:`). The digest is the app's own recipe, pinned so a producer and the app can prove they hash the same bytes — an update then names the item that changed rather than crying wolf about a source where a README moved.
- **The manifest is DERIVED, never hand-edited** — a tool regenerates it from the content. A hand-maintained manifest is a second truth (§1.3).
- **Import only the items the user selects, and record per item.** A source the user did not take must never read as held (the deck-store bug this rule exists to prevent), so records merge per item, never per source, and each keeps the resolved revision plus the item's digest.

### 20.4 It lands beside the bundled content, never inside it

The bundled default is the app's own; imported content is the user's.

- **Imported content is written to app-support**; the shipped asset tree is read-only at runtime and is never overwritten. A downloaded item is never written back into `assets/`.
- **Presence is `bundled ∪ imported`, keyed by item id** — the bundled item is an item like any other, so taking a copy shows one row, marked, not two rows with one id.
- **The bundled default stays the default**: it leads the choice, is the selection at launch, and is not removable.

### 20.5 Offline-first: the import is the only network moment

Content is local once taken; the network is a delivery detail, not a runtime dependency.

- **No network on the reading/playing surface, ever.** An import or an update is the only moment the app opens the network, and it must never creep onto the surface that consumes the content.
- **An update check** runs at start **and** from an explicit control, **only with a network**, is **silent (not an error) when offline**, uses **no timer, no background poll, no push**, and applies **only on the user's confirmation**.

### 20.6 The source is an adapter behind a domain port

Content import is a capability, so it obeys §15's shape: a port in the domain, adapters outside it.

- **Define the port in the domain** (list a source, import the selected items, check for updates, apply one update, remove an item). The transports — a local-file source, an HTTPS source — are adapters.
- **At least two adapters and a contract suite over a fake** (the at-least-two rule, §3): a local-file adapter and a network adapter, both driven by the same contract suite, with the network faked in the gate and the real fetch a manual/opt-in test.
- **One contract, one reader.** An imported item is openable through the *same* port as a bundled one — never a second parser per source. The host is behind the seam, so a git host (Gitea, GitHub, another) is one adapter and a plain file another; a later host is an adapter, not a rewrite.

### 20.7 Never redistribute; disclose what the item is

- **The app never redistributes licensed content.** Import is a user-authenticated fetch or a user-supplied file, nothing else — that is what makes licensed content legal to bring in at all.
- **Each item's licence and attribution are carried in the manifest and shown on the surface** (§17 surface rules): a source declares who made the item and under what terms, and the app repeats that rather than claiming content it does not own.

### 20.8 What a gate can check, and what stays in review

The checkable half earns a test (§2.8): a manifest parse and a digest round-trip against a **checked-in fixture the app did not produce**; a test that the bundled default cannot be overwritten and that an untaken item records as absent; and a grep-style refusal of a token held anywhere but the secret-store adapter. The register half — is the credential in the keystore, is the licence shown, is the network off the play surface — stays in review (§10.32).

---
