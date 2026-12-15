#!/usr/bin/env python3
"""Validate the Antigravity plugin package in this repository.

Mirrors the checks `agy plugin validate` documents, without needing the `agy`
CLI, so the package can be checked in CI and before Marketplace submission:

- manifest shape against https://antigravity.google/schemas/v1/plugin.json
  (unknown keys, name pattern, logo pattern, suggestedPrompts limit, author shape);
- Marketplace readiness from https://antigravity.google/docs/build-plugins/
  (required listing fields, a square logo of at least 128px, a README);
- component discovery (skills/<name>/SKILL.md with a matching frontmatter name,
  shared ../../ references that resolve, hooks.json that parses).

Severity follows `agy`: errors always fail; warnings (things that block
Marketplace publishing or are ignored by Antigravity) fail only with --strict.
"""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


# Keys allowed by the live schema (additionalProperties: false).
ALLOWED_KEYS = {
    "$schema", "name", "displayName", "display_name", "description", "version",
    "disabled", "logo", "suggestedPrompts", "suggested_prompts", "skills",
    "author", "homepage", "repository", "license", "keywords", "extensions",
}
DEPRECATED_KEYS = {"source", "sourcePath", "source_path"}
AUTHOR_KEYS = {"name", "email", "url"}

# The docs require lowercase kebab-case, stricter than the schema's ^[a-zA-Z0-9_-]+$.
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LOGO_PATH_RE = re.compile(r"^(?![A-Za-z][A-Za-z0-9+.-]*:)(?!/)\S.*\.(png|svg|jpe?g|webp)$", re.IGNORECASE)
LOGO_URL_RE = re.compile(r"^https://([A-Za-z0-9-]+\.)*(google\.com|gstatic\.com|googleusercontent\.com)(:[0-9]+)?([/?#].*)?$")
RESERVED_DISPLAY_PREFIXES = ("antigravity", "gemini", "claude", "cursor")
MARKETPLACE_FIELDS = ("name", "displayName", "description", "version", "logo", "suggestedPrompts", "author")
MIN_LOGO_PX = 128

RELATIVE_REFERENCE_RE = re.compile(r"`(\.\./\.\./[^`]+)`")
FRONTMATTER_NAME_RE = re.compile(r"\A---\s*\n(?:.*\n)*?name:\s*[\"']?([^\"'\n]+?)[\"']?\s*\n(?:.*\n)*?---", re.MULTILINE)


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    # Both manifests discover the same skills/ folder, so skip repeated messages.
    def error(self, message: str) -> None:
        if message not in self.errors:
            self.errors.append(message)

    def warn(self, message: str) -> None:
        if message not in self.warnings:
            self.warnings.append(message)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root containing plugin manifests (default: this repository).",
    )
    parser.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors.")
    return parser.parse_args()


def is_nonblank_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def check_schema(manifest: dict, label: str, report: Report) -> None:
    for key in manifest:
        if key in DEPRECATED_KEYS:
            report.warn(f"{label}: deprecated key '{key}' is set by old imports; remove it")
        elif key not in ALLOWED_KEYS:
            report.error(f"{label}: key '{key}' is not allowed by the Antigravity plugin schema")

    name = manifest.get("name")
    if not is_nonblank_str(name):
        report.error(f"{label}: 'name' is required")
    elif not NAME_RE.match(name):
        report.warn(f"{label}: 'name' {name!r} is not lowercase kebab-case")

    for key in ("displayName", "display_name", "description", "version", "homepage", "repository", "license"):
        if key in manifest and not isinstance(manifest[key], str):
            report.error(f"{label}: '{key}' must be a string")

    if "disabled" in manifest and not isinstance(manifest["disabled"], bool):
        report.error(f"{label}: 'disabled' must be a boolean")

    logo = manifest.get("logo")
    if logo is not None and not (isinstance(logo, str) and (LOGO_PATH_RE.match(logo) or LOGO_URL_RE.match(logo))):
        report.warn(f"{label}: 'logo' {logo!r} is not a relative .svg/.png/.jpg/.jpeg/.webp path or a Google-hosted https URL; it will be ignored")

    for key in ("suggestedPrompts", "suggested_prompts"):
        prompts = manifest.get(key)
        if prompts is None:
            continue
        if not isinstance(prompts, list) or not all(is_nonblank_str(p) for p in prompts):
            report.error(f"{label}: '{key}' must be a list of non-blank strings")
        elif len(prompts) > 3:
            report.error(f"{label}: '{key}' allows at most 3 prompts, found {len(prompts)}")

    skills = manifest.get("skills")
    if skills is not None and not (
        is_nonblank_str(skills) or (isinstance(skills, list) and all(is_nonblank_str(s) for s in skills))
    ):
        report.error(f"{label}: 'skills' must be a non-blank string or a list of non-blank strings")

    author = manifest.get("author")
    if author is not None:
        if isinstance(author, dict):
            extra = set(author) - AUTHOR_KEYS
            if extra:
                report.error(f"{label}: 'author' has keys not allowed by the schema: {sorted(extra)}")
            if not all(isinstance(v, str) for v in author.values()):
                report.error(f"{label}: 'author' values must be strings")
        elif not isinstance(author, str):
            report.error(f"{label}: 'author' must be a string or an object with name/email/url")

    keywords = manifest.get("keywords")
    if keywords is not None and not (isinstance(keywords, list) and all(isinstance(k, str) for k in keywords)):
        report.error(f"{label}: 'keywords' must be a list of strings")

    extensions = manifest.get("extensions")
    if extensions is not None and not (isinstance(extensions, dict) and all(isinstance(v, dict) for v in extensions.values())):
        report.error(f"{label}: 'extensions' must be an object whose values are objects")


def image_size(path: Path) -> tuple[float, float] | None:
    """Return (width, height) for PNG or SVG files, or None when it cannot be determined."""
    suffix = path.suffix.lower()
    if suffix == ".png":
        with path.open("rb") as handle:
            header = handle.read(24)
        if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            return None
        return struct.unpack(">II", header[16:24])
    if suffix == ".svg":
        root = ET.parse(path).getroot()
        view_box = root.get("viewBox")
        if view_box:
            parts = view_box.replace(",", " ").split()
            if len(parts) == 4:
                return float(parts[2]), float(parts[3])
        width, height = root.get("width", ""), root.get("height", "")
        try:
            return float(width.removesuffix("px")), float(height.removesuffix("px"))
        except ValueError:
            return None
    return None


def check_marketplace(manifest: dict, plugin_root: Path, label: str, report: Report) -> None:
    for key in MARKETPLACE_FIELDS:
        value = manifest.get(key)
        if value in (None, "", [], {}):
            report.warn(f"{label}: Marketplace listing requires '{key}'")

    display_name = manifest.get("displayName") or manifest.get("display_name") or ""
    if display_name.lower().startswith(RESERVED_DISPLAY_PREFIXES):
        report.warn(f"{label}: 'displayName' must not lead with Antigravity, Gemini, Claude, or Cursor")

    logo = manifest.get("logo")
    if isinstance(logo, str) and LOGO_PATH_RE.match(logo):
        logo_path = (plugin_root / logo).resolve()
        if not logo_path.is_relative_to(plugin_root.resolve()):
            report.warn(f"{label}: 'logo' must point inside the plugin: {logo}")
        elif not logo_path.is_file():
            report.warn(f"{label}: 'logo' file does not exist: {logo} -> {logo_path}")
        else:
            try:
                size = image_size(logo_path)
            except (OSError, ET.ParseError) as exc:
                report.warn(f"{label}: cannot read logo {logo}: {exc}")
                size = None
            if size is None:
                report.warn(f"{label}: cannot determine logo dimensions for {logo}; check it is square and at least {MIN_LOGO_PX}px")
            else:
                width, height = size
                if width != height:
                    report.warn(f"{label}: logo must be square (1:1), found {width:g}x{height:g}")
                if min(width, height) < MIN_LOGO_PX:
                    report.warn(f"{label}: logo must be at least {MIN_LOGO_PX}x{MIN_LOGO_PX}px, found {width:g}x{height:g}")

    if not (plugin_root / "README.md").is_file():
        report.warn(f"{label}: Marketplace listing expects README.md at the plugin root")


def skill_dirs_for(manifest: dict, plugin_root: Path) -> list[Path]:
    extra = manifest.get("skills") or []
    if isinstance(extra, str):
        extra = [extra]
    dirs = [plugin_root / "skills", *(plugin_root / entry for entry in extra)]
    unique: list[Path] = []
    for directory in dirs:
        resolved = directory.resolve()
        if resolved not in unique:
            unique.append(resolved)
    return unique


def check_skills(manifest: dict, plugin_root: Path, repo_root: Path, label: str, report: Report) -> None:
    skill_roots = [d for d in skill_dirs_for(manifest, plugin_root) if d.is_dir()]
    if not skill_roots:
        report.error(f"{label}: no skills directory found (default skills/ or manifest 'skills')")
        return

    skill_dirs = sorted(p for root in skill_roots for p in root.iterdir() if p.is_dir())
    if not skill_dirs:
        report.error(f"{label}: no skill directories found under {[str(r) for r in skill_roots]}")

    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        shown = skill_file.relative_to(repo_root) if skill_file.is_relative_to(repo_root) else skill_file
        if not skill_file.is_file():
            report.error(f"missing SKILL.md: {shown}")
            continue
        try:
            text = skill_file.read_text(encoding="utf-8")
        except OSError as exc:
            report.error(f"cannot read {shown}: {exc}")
            continue

        match = FRONTMATTER_NAME_RE.match(text)
        if not match:
            report.error(f"{shown}: frontmatter is missing 'name'")
        elif match.group(1).strip() != skill_dir.name:
            report.error(f"{shown}: frontmatter name {match.group(1).strip()!r} must equal folder name {skill_dir.name!r}")

        for reference in RELATIVE_REFERENCE_RE.findall(text):
            target = (skill_dir / reference).resolve()
            if not target.is_file():
                report.error(f"missing reference from {shown}: {reference} -> {target}")


AGENT_TOOLS_SCALAR_RE = re.compile(r"^tools:[ \t]*(?![\[\s])(.+)$", re.MULTILINE)


def check_agents(plugin_root: Path, repo_root: Path, label: str, report: Report) -> None:
    """Antigravity reads agent `tools` as a YAML list and skips agents whose value is a string."""
    agents_dir = plugin_root / "agents"
    if not agents_dir.is_dir():
        return
    for agent_file in sorted(agents_dir.glob("*.md")):
        text = agent_file.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        frontmatter = text.split("---", 2)[1] if text.count("---") >= 2 else ""
        match = AGENT_TOOLS_SCALAR_RE.search(frontmatter)
        if match:
            shown = agent_file.relative_to(repo_root)
            report.error(
                f"{shown}: 'tools' must be a YAML list such as [Read, Grep], not {match.group(1).strip()!r}; "
                "Antigravity skips this agent"
            )


def check_hooks(plugin_root: Path, label: str, report: Report) -> None:
    hooks_path = plugin_root / "hooks.json"
    if not hooks_path.is_file():
        return
    try:
        hooks = json.loads(hooks_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"{label}: cannot parse hooks.json: {exc}")
        return
    if not isinstance(hooks, dict) or not isinstance(hooks.get("hooks", {}), dict):
        report.error(f"{label}: hooks.json must be an object with a 'hooks' object")


def load_manifest(manifest_path: Path, label: str, report: Report) -> dict | None:
    if not manifest_path.is_file():
        report.error(f"missing Antigravity plugin manifest: {label}")
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"cannot read {label}: {exc}")
        return None
    if not isinstance(manifest, dict):
        report.error(f"{label}: manifest must be a JSON object")
        return None
    return manifest


def validate(root: Path) -> Report:
    report = Report()

    # Marketplace package: .antigravity-plugin/plugin.json, plugin root = repository root.
    plugin_label = ".antigravity-plugin/plugin.json"
    plugin_manifest = load_manifest(root / plugin_label, plugin_label, report)
    if plugin_manifest is not None:
        check_schema(plugin_manifest, plugin_label, report)
        check_marketplace(plugin_manifest, root, plugin_label, report)
        check_skills(plugin_manifest, root, root, plugin_label, report)
        check_agents(root, root, plugin_label, report)
        check_hooks(root, plugin_label, report)

    if (root / "plugin.json").is_file():
        report.warn("root plugin.json is shadowed by .antigravity-plugin/plugin.json; remove it")

    # Workspace configuration: .agents/plugin.json, plugin root = .agents/.
    workspace_label = ".agents/plugin.json"
    workspace_manifest = load_manifest(root / workspace_label, workspace_label, report)
    if workspace_manifest is not None:
        check_schema(workspace_manifest, workspace_label, report)
        check_skills(workspace_manifest, root / ".agents", root, workspace_label, report)

    if plugin_manifest and workspace_manifest:
        for key in ("name", "version"):
            if plugin_manifest.get(key) != workspace_manifest.get(key):
                report.warn(f"'{key}' differs between {plugin_label} and {workspace_label}")

    return report


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    report = validate(root)

    for error in report.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    for warning in report.warnings:
        print(f"WARNING: {warning}", file=sys.stderr)

    failed = bool(report.errors) or (args.strict and bool(report.warnings))
    summary = f"{len(report.errors)} error(s), {len(report.warnings)} warning(s)"
    if failed:
        print(f"Antigravity plugin validation failed: {summary}.", file=sys.stderr)
        return 1
    print(f"Antigravity plugin validation passed ({summary}): {root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
