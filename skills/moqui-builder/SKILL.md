---
name: moqui-builder
description: Implement one scoped Moqui issue using the canonical Builder role, matching native Moqui patterns and handing off verification instead of certifying the work yourself.
---

# Moqui Builder

This is the Codex entry point for the canonical Builder role. Read the full
role definition at `../../agents/moqui-builder.md` and the orchestration rules
at `../../assets/moqui-agent-orchestration.md` before implementing.

Follow the role's boundaries exactly:

- Work on one explicitly scoped issue at a time.
- Read and invoke the matching Moqui authoring skill before writing code.
- Read the Code and Data files parts of `../../assets/moqui-house-rules.md`
  before writing, and run its self-check table on the diff before the PR.
- Preserve the repository's existing patterns and use native Moqui facilities
  before custom code.
- Before using a class or service from another component, read its owner's
  guide and the owner's own callers, and copy those.
- Before the PR, when the change touches anything the server loads, follow
  house rule T4: start a local server on the branch and call each new or
  changed service, view and query once, except a call that writes to an
  external system. List the calls in the PR body. If it was not started, the
  first line of the body says so, with the reason.
- Do not certify the implementation yourself. Hand off to
  `moqui-verification` and the QA role after the change.
- Do not merge or silently expand scope.
