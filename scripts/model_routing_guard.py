#!/usr/bin/env python3
"""Claude Code hook: enforce the agent team's model routing (watcher rule 4) and fresh workers per issue."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

PLUGIN_PREFIX = "moqui-coding-assistant:"
FRONTIER_MODEL = "opus"
MID_TIER_MODEL = "sonnet"
FRONTIER_ROLES = {"moqui-architect", "moqui-qa-technician", "moqui-business-analyst"}
BUILDER_ROLE = "moqui-builder"
JUDGMENT_PARENT_TYPES = {"Requirements", "Design"}
GITHUB_REF = re.compile(
    r"(?:https?://github\.com/([\w.-]+)/([\w.-]+)/(?:issues|pull)/(\d+))|(?:\b([\w.-]+)/([\w.-]+)#(\d+))"
)
BODY_ISSUE = re.compile(r"\b(?:closes|fixes|resolves|part of)\s+#(\d+)", re.IGNORECASE)
SHORT_REF = re.compile(r"(?<![\w./-])#(\d+)\b")
AGENT_ID = re.compile(r"agentId[\"':\s]+([A-Za-z0-9_-]{6,})")
GH_TIMEOUT_SECONDS = 15

ISSUE_QUERY = """
query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    issueOrPullRequest(number: $number) {
      __typename
      ... on Issue { ...IssueFacts }
      ... on PullRequest {
        body
        closingIssuesReferences(first: 1) { nodes { ...IssueFacts } }
      }
    }
  }
}
fragment IssueFacts on Issue {
  number
  repository { nameWithOwner }
  issueType { name }
  parent { issueType { name } }
  issueFieldValues(first: 20) {
    nodes {
      ... on IssueFieldSingleSelectValue { name field { ... on IssueFieldSingleSelect { name } } }
      ... on IssueFieldTextValue { value field { ... on IssueFieldText { name } } }
    }
  }
}
"""


def state_file() -> Path:
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.expanduser("~/.claude/moqui-agent-team")
    path = Path(base)
    path.mkdir(parents=True, exist_ok=True)
    return path / "workers.json"


def load_workers() -> dict:
    try:
        return json.loads(state_file().read_text())
    except Exception:
        return {}


def save_workers(workers: dict) -> None:
    state_file().write_text(json.dumps(workers, indent=1, sort_keys=True))


def github_refs(text: str) -> list[str]:
    refs = []
    for match in GITHUB_REF.finditer(text or ""):
        owner, repo, number = (match.group(1), match.group(2), match.group(3)) if match.group(1) else (
            match.group(4), match.group(5), match.group(6))
        ref = f"{owner}/{repo}#{number}".lower()
        if ref not in refs:
            refs.append(ref)
    return refs


def github_item(ref: str) -> dict | None:
    owner_repo, number = ref.split("#")
    owner, repo = owner_repo.split("/")
    command = ["gh", "api", "graphql", "-f", f"query={ISSUE_QUERY}", "-f", f"owner={owner}", "-f", f"repo={repo}",
               "-F", f"number={number}"]
    try:
        answer = subprocess.run(command, capture_output=True, text=True, timeout=GH_TIMEOUT_SECONDS)
        return json.loads(answer.stdout)["data"]["repository"]["issueOrPullRequest"]
    except Exception:
        return None


def issue_facts(ref: str) -> dict | None:
    found = github_item(ref)
    if not found:
        return None
    owner, repo = ref.split("#")[0].split("/")
    if found["__typename"] != "PullRequest":
        return found
    closing = found["closingIssuesReferences"]["nodes"]
    if closing:
        return closing[0]
    body_issue = BODY_ISSUE.search(found.get("body") or "")
    if body_issue:
        return issue_facts(f"{owner}/{repo}#{body_issue.group(1)}".lower())
    return None


def effort_of(facts: dict) -> str | None:
    for node in (facts.get("issueFieldValues") or {}).get("nodes") or []:
        field_name = ((node or {}).get("field") or {}).get("name")
        if field_name and field_name.lower() == "effort":
            return node.get("name") or node.get("value")
    return None


def required_model(role: str, facts: dict | None) -> tuple[str, str]:
    effort = effort_of(facts) if facts else None
    if effort and effort.lower() == "high":
        return FRONTIER_MODEL, "the issue's Effort is High"
    if effort and effort.lower() == "low":
        return MID_TIER_MODEL, "the issue's Effort is Low"
    if role in FRONTIER_ROLES:
        return FRONTIER_MODEL, f"{role} always gets the frontier model"
    parent_type = (((facts or {}).get("parent") or {}).get("issueType") or {}).get("name")
    if parent_type in JUDGMENT_PARENT_TYPES:
        return FRONTIER_MODEL, f"a build under a {parent_type} issue gets the frontier model"
    return MID_TIER_MODEL, "a routine build or defect gets the mid-tier model"


def deny(reason: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": reason}}))
    sys.exit(0)


def check_agent_call(tool_input: dict) -> None:
    role = (tool_input.get("subagent_type") or "")[len(PLUGIN_PREFIX):]
    refs = github_refs(tool_input.get("prompt", ""))
    if not refs:
        deny(f"Agent team rule 4: a {role} brief must name its GitHub issue or PR (full URL or owner/repo#n), "
             "so the model can be routed from the issue's type and Effort.")
    facts = issue_facts(refs[0])
    model, why = required_model(role, facts)
    unread = "" if facts else f" No issue facts were found for {refs[0]}, so only the role rule applied."
    if tool_input.get("model") != model:
        given = tool_input.get("model") or "none"
        deny(f"Agent team rule 4: {role} on {refs[0]} needs model \"{model}\" ({why}); the call gives \"{given}\". "
             f"Set model to \"{model}\", or set the issue's Effort field for an exception.{unread}")


def links_to_worker(ref: str, worker_refs: list[str]) -> bool:
    facts = issue_facts(ref)
    return bool(facts) and f"{facts['repository']['nameWithOwner']}#{facts['number']}".lower() in worker_refs


def deny_resume(tool_input: dict, worker: dict) -> None:
    deny(f"Agent team rule: worker {tool_input.get('to')} ({worker['role']}) was started for "
         f"{', '.join(worker['refs'])}. A new issue or PR gets a fresh worker; start one with the Agent tool.")


def check_full_refs(tool_input: dict, worker: dict, named: list[str]) -> None:
    if set(named) & set(worker["refs"]):
        return
    if any(links_to_worker(ref, worker["refs"]) for ref in named):
        return
    deny_resume(tool_input, worker)


def check_short_refs(tool_input: dict, worker: dict) -> None:
    if not worker["refs"]:
        return
    home_repo = worker["refs"][0].split("#")[0]
    for number in dict.fromkeys(SHORT_REF.findall(tool_input.get("message", ""))):
        ref = f"{home_repo}#{number}"
        if ref in worker["refs"] or not github_item(ref):
            continue
        if not links_to_worker(ref, worker["refs"]):
            deny_resume(tool_input, worker)


def check_resume(tool_input: dict) -> None:
    worker = load_workers().get(tool_input.get("to", ""))
    if not worker:
        return
    named = github_refs(tool_input.get("message", ""))
    if named:
        check_full_refs(tool_input, worker, named)
    else:
        check_short_refs(tool_input, worker)


def record_worker(tool_input: dict, tool_response) -> None:
    match = AGENT_ID.search(json.dumps(tool_response))
    if not match:
        return
    refs = github_refs(tool_input.get("prompt", ""))
    for ref in list(refs):
        facts = issue_facts(ref)
        if facts and facts.get("number"):
            own = f"{facts['repository']['nameWithOwner']}#{facts['number']}".lower()
            if own not in refs:
                refs.append(own)
    workers = load_workers()
    workers[match.group(1)] = {"role": tool_input.get("subagent_type", ""), "refs": refs}
    save_workers(workers)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool_name = payload.get("tool_name")
    tool_input = payload.get("tool_input") or {}
    event = payload.get("hook_event_name")
    is_team_agent = tool_name == "Agent" and (tool_input.get("subagent_type") or "").startswith(PLUGIN_PREFIX)
    if event == "PreToolUse" and is_team_agent:
        check_agent_call(tool_input)
    elif event == "PreToolUse" and tool_name == "SendMessage":
        check_resume(tool_input)
    elif event == "PostToolUse" and is_team_agent:
        record_worker(tool_input, payload.get("tool_response"))
    sys.exit(0)


if __name__ == "__main__":
    main()
