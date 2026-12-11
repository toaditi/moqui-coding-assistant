#!/usr/bin/env python3
"""Find pointers to private HotWax code in this public plugin: HotWax code paths, and links or issue and PR numbers of repos not confirmed public."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

HOTWAX_CODE_PATH = re.compile(r"\bco/hotwax/[\w./-]*")
REPO_POINTERS = (
    ("repo name or link", re.compile(r"(?<![\w.-])((?:hotwax|hotwaxsystems)/[\w.-]+)")),
    ("issue or PR number", re.compile(r"\b((?:hotwax|hotwaxsystems)/[\w.-]+)#\d+", re.IGNORECASE)),
)
CODE_FILE_NAME = re.compile(r"(?<![\w*.-])([A-Za-z]\w*\.(?:xml|groovy|java|ftl))(?![\w.-])")
NAMED_REPO_POINTERS = (
    ("component location", re.compile(r"component://([\w-]+)")),
    ("component folder", re.compile(r"\bcomponent/([\w-]+)/")),
    ("path in a repo", re.compile(r"(?<![\w/.-])([a-z][\w-]*)/(?:service|entity|data|screen|src|template|graphql|docs)/")),
    ("issue or PR number", re.compile(r"\b([a-z][\w-]*-[\w-]+)`?\s*(?:PR\s*)?#\d+")),
)
PUBLIC_CODE_REPOS = ("moqui/moqui-framework", "moqui/moqui-runtime", "moqui/mantle-udm", "moqui/mantle-usl",
                     "hotwax/moqui-framework")
repo_is_public: dict[str, bool] = {}
repo_is_private: dict[str, bool] = {}
public_file_names: set[str] = set()
private_component_names: set[str] = set()
PRIVATE_REPO_OWNERS = ("hotwax", "hotwaxsystems")
ENGLISH_WORDS_FILE = Path("/usr/share/dict/words")
TEXT_SUFFIXES = {".md", ".xml", ".json", ".py", ".groovy", ".java", ".ftl", ".yml", ".yaml", ".txt", ".sh"}
THIS_SCRIPT = Path(__file__).resolve()


def tracked_files(root: Path) -> list[Path]:
    listed = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=True)
    return [root / name for name in listed.stdout.splitlines()]


def files_to_scan(root: Path, paths: list[str]) -> list[Path]:
    candidates = [Path(p).resolve() for p in paths] if paths else tracked_files(root)
    return [p for p in candidates if p.is_file() and p.suffix in TEXT_SUFFIXES and p.resolve() != THIS_SCRIPT]


def is_public(repo: str) -> bool:
    name = repo.lower().rstrip(".").removesuffix(".git")
    if name not in repo_is_public:
        visibility = subprocess.run(["gh", "api", f"repos/{name}", "--jq", ".visibility"],
                                    capture_output=True, text=True)
        repo_is_public[name] = visibility.returncode == 0 and visibility.stdout.strip() == "public"
    return repo_is_public[name]


def is_private_hotwax_repo(name: str) -> bool:
    if name not in repo_is_private:
        visibility = subprocess.run(["gh", "api", f"repos/hotwax/{name}", "--jq", ".visibility"],
                                    capture_output=True, text=True)
        repo_is_private[name] = visibility.returncode == 0 and visibility.stdout.strip() == "private"
    return repo_is_private[name]


def load_public_file_names() -> None:
    for repo in PUBLIC_CODE_REPOS:
        tree = subprocess.run(["gh", "api", f"repos/{repo}/git/trees/HEAD?recursive=1", "--jq", ".tree[].path"],
                              capture_output=True, text=True)
        if tree.returncode != 0:
            sys.exit(f"Cannot read the file list of {repo}. Sign the GitHub CLI in.")
        public_file_names.update(path.rsplit("/", 1)[-1] for path in tree.stdout.splitlines())


def english_words() -> set[str] | None:
    if not ENGLISH_WORDS_FILE.is_file():
        return None
    return {word.lower() for word in ENGLISH_WORDS_FILE.read_text(errors="replace").split()}


def is_plain_english(name: str, words: set[str] | None) -> bool:
    if "-" in name:
        return False
    if words is None or name in words:
        return True
    singular = name.removesuffix("s")
    return len(singular) > 3 and singular in words


def load_private_component_names() -> None:
    words = english_words()
    for owner in PRIVATE_REPO_OWNERS:
        repos = subprocess.run(["gh", "api", "--paginate", f"orgs/{owner}/repos?type=private&per_page=100",
                                "--jq", ".[].name"], capture_output=True, text=True)
        names = repos.stdout.split()
        if repos.returncode != 0 or not names:
            sys.exit(f"Cannot list the private repositories of {owner}. Sign the GitHub CLI in with read access to them.")
        for name in names:
            for component in {name, name.removeprefix("hotwax-")}:
                if not is_plain_english(component, words):
                    private_component_names.add(component)


def private_component_words(line: str) -> list[str]:
    words = re.findall(r"(?<![\w./:-])[a-z][a-z0-9]*(?:-[a-z0-9]+)*(?![\w/:-]|\.\w)", line)
    return [word for word in words if word in private_component_names]


def findings_in(path: Path) -> list[str]:
    found = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        for match in HOTWAX_CODE_PATH.finditer(line):
            found.append(f"{path}:{line_number}: path into HotWax code: {match.group(0)}")
        for kind, pattern in REPO_POINTERS:
            for match in pattern.finditer(line):
                if not is_public(match.group(1)):
                    found.append(f"{path}:{line_number}: {kind} to a repo not confirmed public: {match.group(0)}")
        for kind, pattern in NAMED_REPO_POINTERS:
            for match in pattern.finditer(line):
                if is_private_hotwax_repo(match.group(1)):
                    found.append(f"{path}:{line_number}: {kind} in a private repo: {match.group(0)}")
        for word in private_component_words(line):
            found.append(f"{path}:{line_number}: name of a private repo: {word}")
        for match in CODE_FILE_NAME.finditer(line):
            if match.group(1) not in public_file_names:
                found.append(f"{path}:{line_number}: code file not in a public Moqui repo: {match.group(1)}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Plugin checkout to scan when no paths are given.")
    parser.add_argument("paths", nargs="*", help="Files to scan. Default: every file git tracks under --root.")
    args = parser.parse_args()
    load_public_file_names()
    load_private_component_names()
    findings = [f for path in files_to_scan(Path(args.root).resolve(), args.paths) for f in findings_in(path)]
    for finding in findings:
        print(finding)
    if findings:
        print(f"{len(findings)} private pointer(s). Name the service, entity or field, or copy the code piece in.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
