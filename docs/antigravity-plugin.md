# Antigravity plugin layout, validation, and publishing

This repository contains an Antigravity plugin, declared in `.antigravity-plugin/plugin.json`, and workspace configuration under `.agents/`. The plugin root is the repository root. Antigravity discovers `skills/`, `agents/`, and `hooks.json` there by default, so the manifest does not list them.

## Manifest

`.antigravity-plugin/plugin.json` follows the [Antigravity plugin schema](https://antigravity.google/schemas/v1/plugin.json), which rejects unknown keys. It carries the fields the Marketplace listing needs: `name`, `displayName`, `description`, `version`, `logo`, `suggestedPrompts` (at most three), and `author`.

Keep `version` in step with `.claude-plugin/plugin.json` and `.agents/plugin.json` when you release.

Antigravity-only manifests do not use the Claude or Codex fields `agents`, `hooks`, `mcpServers`, or `interface`. Antigravity reads MCP servers from `mcp_config.json`, not `.mcp.json`. `.mcp.json` stays in the repository for Claude and Codex, and Antigravity ignores it.

There is no root `plugin.json`: `.antigravity-plugin/plugin.json` would shadow it.

`assets/logo.png` is the Marketplace logo, a 512×512 PNG with about 10% transparent padding. The logo must be square, at least 128×128px, and in `.svg`, `.png`, `.jpg`, `.jpeg`, or `.webp` format.

## Keep the package self-contained

The skill files are not independent single-file prompts. Several of them load shared material through relative paths such as `../../assets/...` and `../../scripts/...`. The agent-team skill also uses `../../agents/...` and `../../docs/...`. As a result, packaging only the `skills/` directory produces an incomplete installation.

When copying or publishing the plugin for Google Antigravity (Antigravity IDE, Antigravity 2.0, or `agy` CLI), preserve these paths:

```text
.antigravity-plugin/plugin.json
.agents/plugin.json
README.md
skills/*/SKILL.md
assets/*.md
assets/logo.png
agents/*.md
docs/*.md
scripts/*.py
hooks.json
```

The four role files under `agents/` are canonical definitions. Their matching skills under `skills/moqui-architect/`, `skills/moqui-builder/`, `skills/moqui-business-analyst/`, and `skills/moqui-qa-technician/` are entry points that load those definitions.

## Validate

Run the repository validator from the repository root:

```bash
python3 scripts/validate_antigravity_plugin.py --strict
```

It mirrors the checks `agy plugin validate` documents and does not need the `agy` CLI. It checks:

- the manifest against the Antigravity schema (allowed keys, kebab-case `name`, `logo` format, at most three `suggestedPrompts`, `author` shape);
- the Marketplace listing fields, a square logo of at least 128px, and `README.md`;
- that each skill folder has a `SKILL.md` whose frontmatter `name` equals the folder name;
- that agent `tools` frontmatter is a YAML list such as `[Read, Grep]`, because Antigravity skips agents whose `tools` is a string;
- that shared `../../` references from skills resolve; and
- that `hooks.json` parses.

Errors always fail. Warnings are problems that block Marketplace publishing, and they fail only with `--strict`.

With the `agy` CLI installed, confirm with the official validator:

```bash
agy plugin validate --strict .
```

Because this repository also ships Claude and Codex packages, `agy` warns about two files Antigravity ignores: `.mcp.json` and `hooks/hooks.json`. Both belong to the Claude Code package. The Antigravity docs treat these as expected in multi-tool repositories. Resolve every other warning.

## Publish to the Antigravity Marketplace

There is no `agy` publish command. Antigravity lists partner plugins through a form:

1. Run both validators above with no errors and no unresolved warnings.
2. Test locally: `agy plugin install .`, then `agy plugin list --json`.
3. Submit the repository through the [Antigravity Marketplace partner intake form](https://forms.gle/2EX5RFYPoJe1UgxR9).

Once listed, users install the plugin with `agy plugin install moqui-coding-assistant@antigravity-plugins-partners`.

## Usage in Antigravity

1. **Workspace setup**: Open this repository in Antigravity IDE or Antigravity 2.0. Antigravity detects the `.agents/` folder and registers the project skills and roles.
2. **Plugin installation**: Run `agy plugin install https://github.com/toaditi/moqui-coding-assistant`, or copy the repository into your global plugins folder (`~/.gemini/config/plugins/moqui-coding-assistant`).
