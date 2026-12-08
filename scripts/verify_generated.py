#!/usr/bin/env python3
"""Verify cross-file consistency of the committed registry snapshot."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected an object in {path}")
    return value


def verify_snapshot(api: Path) -> None:
    revision = _load(api / "revision.json").get("registry_revision")
    if not isinstance(revision, str) or not revision:
        raise ValueError("revision.json must contain a registry_revision")

    index = _load(api / "index.json")
    packages = index.get("packages")
    if not isinstance(packages, list):
        raise ValueError("index.json must contain a packages list")

    names: set[str] = set()
    for summary in packages:
        if not isinstance(summary, dict) or not isinstance(summary.get("name"), str):
            raise ValueError("Every index package must have a name")
        name = summary["name"]
        if name in names:
            raise ValueError(f"Duplicate package in index: {name}")
        names.add(name)
        for directory in ("package", "details"):
            record = _load(api / directory / f"{name}.json")
            if record.get("name") != name:
                raise ValueError(f"Package name mismatch in {directory}/{name}.json")
            if record.get("registry_revision") != revision:
                raise ValueError(f"Registry revision mismatch in {directory}/{name}.json")

    audit = _load(api / "audit.json")
    if audit.get("registry_revision") != revision:
        raise ValueError("Registry revision mismatch in audit.json")
    entries = audit.get("entries")
    if not isinstance(entries, list):
        raise ValueError("audit.json must contain an entries list")
    audit_names = {
        entry.get("name")
        for entry in entries
        if isinstance(entry, dict) and isinstance(entry.get("name"), str)
    }
    if audit_names != names:
        raise ValueError("Audit and index package names do not match")


BINDINGS = (
    # (file, key, noun): adapters.json binds adapter shortnames, models.json model prefixes.
    ("adapters.json", "adapters", "adapter shortname"),
    ("models.json", "models", "model prefix"),
)


def verify_bindings(
    api: Path,
    revision: str,
    base: dict[str, Any] | None = None,
    *,
    filename: str = "adapters.json",
    key: str = "adapters",
    noun: str = "adapter shortname",
) -> None:
    """``filename`` binds each name to one package, never a reserved name, and keeps every
    binding ``base`` (the target branch's file) had."""

    document = _load(api / filename)
    if document.get("registry_revision") != revision:
        raise ValueError(f"Registry revision mismatch in {filename}")
    bindings, reserved = document.get(key), document.get("reserved")
    if not isinstance(bindings, dict) or not all(
        isinstance(name, str) and isinstance(package, str) for name, package in bindings.items()
    ):
        raise ValueError(f"{filename} must map each {noun} to a package name")
    if not isinstance(reserved, list) or not all(isinstance(name, str) for name in reserved):
        raise ValueError(f"{filename} must list its reserved names")
    if taken := sorted(set(bindings) & set(reserved)):
        raise ValueError(f"{filename} binds reserved names: {', '.join(taken)}")
    if base is None:
        return
    for name, package in (base.get(key) or {}).items():
        if bindings.get(name) != package:
            raise ValueError(
                f"{noun} {name!r} belongs to {package}; "
                f"this change {'rebinds' if name in bindings else 'drops'} it"
            )
    if dropped := sorted(set(base.get("reserved") or []) - set(reserved)):
        raise ValueError(f"{filename} dropped reserved names: {', '.join(dropped)}")


def _base_file(ref: str, root: Path, filename: str) -> dict[str, Any] | None:
    shown = subprocess.run(
        ["git", "show", f"{ref}:generated/v1/{filename}"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return json.loads(shown.stdout) if shown.returncode == 0 else None


def main() -> None:
    parser = argparse.ArgumentParser(description="Check the generated registry snapshot.")
    parser.add_argument(
        "--base", help="a Git ref whose adapter shortname and model prefix bindings must remain"
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    api = root / "generated" / "v1"
    verify_snapshot(api)
    revision = _load(api / "revision.json")["registry_revision"]
    for filename, key, noun in BINDINGS:
        base = _base_file(args.base, root, filename) if args.base else None
        verify_bindings(api, revision, base, filename=filename, key=key, noun=noun)
    print("Registry snapshot is internally consistent")


if __name__ == "__main__":
    main()
