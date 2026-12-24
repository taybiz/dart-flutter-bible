"""Dagger CI module for the dart-flutter-bible — the reference module.

The bible's own gate (bible §2.10): `example/` is a single-package melos workspace
(Topology C), so its `melos run verify` script is format-check -> analyze -> test.

This is also the module a Dart or Flutter repo copies from. It carries the container
shape every gate needs: the estate pub mirror pinned as `PUB_HOSTED_URL` (without it
the container's `dart pub get` rewrites pubspec.lock to pub.dev), a `pub-cache` volume
so runs are cached, and the Flutter image only where a Flutter build runs. A consumer
repo copies this shape into its own module (`.dagger/modules/<repo>`) rather than
inventing a second pipeline.

The module is named `dart_flutter_bible` (not "bible") because the estate has more
than one thing called a bible — say which one.

Run the gate (engine on the lab2 cluster):

    export DAGGER_ENGINE='tcp://192.168.44.71:31234'
    dagger call verify
    dagger call analyze
    dagger call test
    dagger call flutter-version
    dagger call build-web app=apps/web
"""

from __future__ import annotations

from dagger import function, object_type
from dagger_clients.core import Container, Directory, Workspace, core

# The two images a Dart/Flutter gate ever needs. Dagger pins the digests in dagger.lock.
DART_IMAGE = "dart:stable"
FLUTTER_IMAGE = "ghcr.io/cirruslabs/flutter:stable"
# The estate's pub mirror. Without it `dart pub get` inside the container rewrites
# pubspec.lock to pub.dev and the workspace's mirror-lock gate fails on the drift.
PUB_HOSTED_URL = "https://pub.lab.taybiz.com"
# The bible's example package is a single-package melos workspace (Topology C): its
# `melos:` scripts in example/pubspec.yaml are the gate.
EXAMPLE_DIR = "example"


@object_type
class DartFlutterBible:
    source: Directory

    @classmethod
    def create(cls, ws: Workspace) -> DartFlutterBible:
        return cls(
            source=ws.directory(
                "/",
                exclude=["**/.dagger", "**/.git"],
                gitignore=True,
            )
        )

    def _dart(self, workdir: str) -> Container:
        """The Dart gate container: image, source, pub mirror, cached pub cache."""
        return (
            core()
            .container()
            .from_(DART_IMAGE)
            .with_directory("/src", self.source)
            .with_workdir(f"/src/{workdir}")
            .with_env_variable("PUB_HOSTED_URL", PUB_HOSTED_URL)
            .with_mounted_cache("/root/.pub-cache", core().cache_volume("pub-cache"))
        )

    def _flutter(self, workdir: str) -> Container:
        """The Flutter container: the SDK lives in the engine, never on the CLI host."""
        return (
            core()
            .container()
            .from_(FLUTTER_IMAGE)
            .with_directory("/src", self.source)
            .with_workdir(f"/src/{workdir}")
            .with_env_variable("PUB_HOSTED_URL", PUB_HOSTED_URL)
            .with_mounted_cache("/root/.pub-cache", core().cache_volume("pub-cache"))
        )

    def _example(self) -> Container:
        """The example package resolved, ready for one of its `melos:` scripts."""
        return self._dart(EXAMPLE_DIR).with_exec(["dart", "pub", "get"])

    async def _melos(self, task: str) -> str:
        return await self._example().with_exec(["dart", "run", "melos", "run", task]).stdout()

    @function
    async def verify(self) -> str:
        """The whole gate (`melos run verify`): format-check, analyze, test."""
        return await self._melos("verify")

    @function
    async def analyze(self) -> str:
        """The analyzer gate only (`melos run analyze`)."""
        return await self._melos("analyze")

    @function
    async def test(self) -> str:
        """The test gate only (`melos run test`)."""
        return await self._melos("test")

    @function
    async def flutter_version(self) -> str:
        """Report the Flutter SDK the web build uses (the Flutter image pulls and runs)."""
        return await self._flutter(".").with_exec(["flutter", "--version"]).stdout()

    @function
    async def build_web(self, app: str = "apps/web", release: bool = True) -> Directory:
        """Build a Flutter web bundle from `app` and return its output directory."""
        args = ["flutter", "build", "web"]
        if release:
            args.append("--release")
        built = (
            self._flutter(app)
            .with_exec(["flutter", "pub", "get"])
            .with_exec(args)
        )
        return built.directory(f"/src/{app}/build/web")
