#!/usr/bin/env python3

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


# -----------------------------
# Config
# -----------------------------

HEADER_MAX = 68
SUBJECT_MAX = 50
BODY_LINE_MAX = 72
FOOTER_LINE_MAX = 72

# Your template shows <type>(<scope>)!: <subject>.
# Conventional commits usually make scope optional.
# Set this to True if you want to require scope every time.
REQUIRE_SCOPE = False

# Your template contains a body section and says the body should explain WHY.
# Set this to False if you want to allow subject-only commits.
REQUIRE_BODY = True

# Imperative mood is hard to check perfectly, so this hook enforces that the
# subject starts with one of your recommended verbs.
REQUIRE_RECOMMENDED_VERB = True

ALLOWED_TYPES = {
    "feat",
    "fix",
    "refactor",
    "perf",
    "docs",
    "test",
    "build",
    "ci",
    "chore",
    "style",
    "revert",
}

RECOMMENDED_VERBS = {
    "add",
    "remove",
    "discard",
    "fix",
    "update",
    "improve",
    "refactor",
    "simplify",
    "rename",
    "migrate",
    "revert",
    "bump",
    "pin",
    "allow",
    "enable",
    "disable",
    "configure",
    "provision",
    "optimize",
}


HEADER_RE = re.compile(
    r"^(?P<type>[a-z]+)"
    r"(?:\((?P<scope>[A-Za-z0-9._/-]+)\))?"
    r"(?P<breaking>!)?"
    r": "
    r"(?P<subject>\S.*)$"
)

CLOSES_RE = re.compile(r"^Closes: #\d+(?:\s*,\s*#\d+)*$")

REF_TARGET = r"(?:#\d+|PR\s+#?\d+)"
REFS_RE = re.compile(rf"^Refs: {REF_TARGET}(?:\s*/\s*{REF_TARGET})*$")

COAUTHORED_RE = re.compile(
    r"^Co-authored-by: [^<>\n]+ <[^<>\s@]+@[^<>\s@]+\.[^<>\s@]+>$"
)
SIGNOFF_RE = re.compile(r"^Signed-off-by: [^<>\s][^<>\n]* <[^<>\s@]+@[^<>\s@]+>$")

TEMPLATE_HEADER_RE = re.compile(
    r"^# ={50}\n"
    r"(?:# git-tools commit template\n)?"
    r"# [Ii]nstalled by git-tools(?:; safe to replace\.| \(\S+\))\n"
    r"(?:# Managed file: safe to replace by running bin/git-tools again\.\n)?"
    r"# ={50}$",
    re.MULTILINE,
)

SCISSORS_SUFFIX = " ------------------------ >8 ------------------------"
AUTO_COMMENT_PREFIXES = "#;@!$%^&|:"


# -----------------------------
# Helpers
# -----------------------------

def git_comment_setting() -> str:
    try:
        output = subprocess.check_output(
            [
                "git",
                "config",
                "--null",
                "--get-regexp",
                r"^core\.comment(char|string)$",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return "#"

    records = [record for record in output.split("\0") if record]
    _, value = records[-1].split("\n", 1)
    return value or "#"


def is_verbose_cut_line(
    lines: list[str],
    index: int,
    comment_prefix: str,
) -> bool:
    if lines[index] != f"{comment_prefix}{SCISSORS_SUFFIX}":
        return False

    cursor = index + 1
    while cursor < len(lines) and lines[cursor].startswith(comment_prefix):
        cursor += 1

    advisory_count = cursor - index - 1
    return (
        advisory_count >= 2
        and cursor < len(lines)
        and lines[cursor].startswith("diff --git ")
    )


def verbose_cut_index(lines: list[str], comment_prefix: str) -> int | None:
    for index in range(len(lines)):
        if is_verbose_cut_line(lines, index, comment_prefix):
            return index

    return None


def git_comment_prefix(lines: list[str]) -> str | None:
    comment = git_comment_setting()

    if comment.lower() == "auto":
        # Git does not expose its auto selection, but a verbose cut line does.
        for index in range(len(lines) - 1, -1, -1):
            line = lines[index]
            if (
                len(line) == len(SCISSORS_SUFFIX) + 1
                and line[0] in AUTO_COMMENT_PREFIXES
                and line[1:] == SCISSORS_SUFFIX
                and is_verbose_cut_line(lines, index, line[0])
            ):
                return line[0]

        return None

    return comment


def read_commit_message(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    detected_prefix = git_comment_prefix(lines)
    comment_prefix = detected_prefix or "#"

    # The commit-msg hook runs before Git removes a verbose diff from the file.
    cut_index = verbose_cut_index(lines, comment_prefix)
    if cut_index is not None:
        lines = lines[:cut_index]

    # A prefix of "# " leaves bare "#" lines. An unresolved auto selection
    # can't guarantee that Git will strip the template either.
    if detected_prefix != "#" and TEMPLATE_HEADER_RE.search("\n".join(lines)):
        raise ValueError(
            "remove the git-tools template instructions from the message; "
            "Git may keep them with the current comment prefix"
        )

    # Ignore template/comment lines from .gitmessage.
    lines = [
        line
        for line in lines
        if not line.startswith(comment_prefix)
    ]

    # Match Git cleanup behavior for template/editor padding around the message.
    while lines and lines[0].strip() == "":
        lines.pop(0)

    # Ignore trailing blank lines.
    while lines and lines[-1].strip() == "":
        lines.pop()

    return lines


def looks_like_footer_line(line: str) -> bool:
    return (
        line.startswith("BREAKING CHANGE: ")
        or line.startswith("Closes: ")
        or line.startswith("Refs: ")
        or line.startswith("Co-authored-by: ")
        or line.startswith("Signed-off-by:")
    )


def split_body_and_footer(
    content: list[tuple[int, str]],
) -> tuple[list[tuple[int, str]], list[tuple[int, str]]]:
    """Collect trailing paragraphs made entirely of supported footer lines."""
    # Git can add a separate sign-off paragraph after a breaking-change footer.
    # Only move the boundary at blank lines so prose stays in the body.
    separator = len(content)
    for index in range(len(content) - 1, -1, -1):
        _, line = content[index]
        if not line.strip():
            separator = index
        elif not looks_like_footer_line(line):
            return content[:separator], content[separator + 1:]

    return [], content


def first_word(text: str) -> str:
    match = re.match(r"[A-Za-z]+", text.strip())
    return match.group(0).lower() if match else ""


# -----------------------------
# Validation
# -----------------------------

def validate_header(header: str, errors: list[str]) -> dict[str, str | None]:
    if len(header) > HEADER_MAX:
        errors.append(
            f"header is {len(header)} characters; max is {HEADER_MAX}"
        )

    match = HEADER_RE.match(header)

    if not match:
        errors.append(
            "title must match '<type>(<scope>)!: <subject>', "
            "'<type>(<scope>): <subject>', "
            "'<type>!: <subject>', or "
            "'<type>: <subject>'"
        )
        return {
            "type": None,
            "scope": None,
            "breaking": None,
            "subject": None,
        }

    commit_type = match.group("type")
    scope = match.group("scope")
    breaking = match.group("breaking")
    subject = match.group("subject")

    if commit_type not in ALLOWED_TYPES:
        errors.append(
            f"invalid type '{commit_type}'; allowed types are: "
            f"{', '.join(sorted(ALLOWED_TYPES))}"
        )

    if REQUIRE_SCOPE and not scope:
        errors.append("scope is required; expected '<type>(<scope>): <subject>'")

    if len(subject) > SUBJECT_MAX:
        errors.append(
            f"subject is {len(subject)} characters; max is {SUBJECT_MAX}"
        )

    if not subject[0].isupper():
        errors.append("subject must start with a capital letter")

    if subject.rstrip().endswith("."):
        errors.append("subject must not end with a period")

    if REQUIRE_RECOMMENDED_VERB:
        verb = first_word(subject)

        if verb not in RECOMMENDED_VERBS:
            errors.append(
                f"subject should start with a recommended imperative verb; "
                f"got '{verb or '<none>'}'. Recommended verbs: "
                f"{', '.join(sorted(RECOMMENDED_VERBS))}"
            )

    return {
        "type": commit_type,
        "scope": scope,
        "breaking": breaking,
        "subject": subject,
    }


def validate_body(
    body_lines: list[tuple[int, str]],
    errors: list[str],
) -> None:
    has_body_text = any(line.strip() for _, line in body_lines)

    if REQUIRE_BODY and not has_body_text:
        errors.append("body is required and must explain why the change is needed")

    for line_number, line in body_lines:
        if len(line) > BODY_LINE_MAX:
            errors.append(
                f"body line {line_number} is {len(line)} characters; "
                f"max is {BODY_LINE_MAX}"
            )


def validate_footer(
    footer_lines: list[tuple[int, str]],
    header_is_breaking: bool,
    errors: list[str],
) -> None:
    has_breaking_footer = False

    for line_number, line in footer_lines:
        if not line.strip():
            continue

        if len(line) > FOOTER_LINE_MAX:
            errors.append(
                f"footer line {line_number} is {len(line)} characters; "
                f"max is {FOOTER_LINE_MAX}"
            )

        if line.startswith("BREAKING CHANGE: "):
            has_breaking_footer = True

            details = line.removeprefix("BREAKING CHANGE: ").strip()
            if not details:
                errors.append(
                    f"footer line {line_number} must include breaking-change details"
                )

        elif line.startswith("Closes: "):
            if not CLOSES_RE.match(line):
                errors.append(
                    f"footer line {line_number} must look like 'Closes: #123'"
                )

        elif line.startswith("Refs: "):
            if not REFS_RE.match(line):
                errors.append(
                    f"footer line {line_number} must look like "
                    f"'Refs: #123', 'Refs: PR #123', or 'Refs: #123 / PR #456'"
                )

        elif line.startswith("Co-authored-by: "):
            if not COAUTHORED_RE.match(line):
                errors.append(
                    f"footer line {line_number} must look like "
                    f"'Co-authored-by: Name <email@example.com>'"
                )

        elif line.startswith("Signed-off-by:"):
            if not SIGNOFF_RE.match(line):
                errors.append(
                    f"footer line {line_number} must look like "
                    f"'Signed-off-by: Name <email@example.com>'"
                )

        else:
            errors.append(
                f"footer line {line_number} uses an unsupported footer format"
            )

    if header_is_breaking and not has_breaking_footer:
        errors.append(
            "breaking commits must include footer: "
            "'BREAKING CHANGE: <details>'"
        )

    if has_breaking_footer and not header_is_breaking:
        errors.append(
            "commits with 'BREAKING CHANGE:' footer must include '!' in the title"
        )


def validate_commit_message(lines: list[str]) -> list[str]:
    errors: list[str] = []

    if not lines:
        return ["commit message must not be empty"]

    header = lines[0]

    header_data = validate_header(header, errors)
    header_is_breaking = bool(header_data["breaking"])

    if len(lines) > 1 and lines[1].strip() != "":
        errors.append("line 2 must be blank between title and body/footer")
        content = [
            (line_number, line)
            for line_number, line in enumerate(lines[1:], start=2)
        ]
    else:
        content = [
            (line_number, line)
            for line_number, line in enumerate(lines[2:], start=3)
        ]

    body_lines, footer_lines = split_body_and_footer(content)

    validate_body(body_lines, errors)
    validate_footer(footer_lines, header_is_breaking, errors)

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: commit-msg <commit-message-file>", file=sys.stderr)
        return 1

    message_path = Path(sys.argv[1])

    try:
        lines = read_commit_message(message_path)
    except OSError as exc:
        print(f"cannot read commit message file: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        errors = [str(exc)]
    else:
        errors = validate_commit_message(lines)

    if errors:
        print("Invalid commit message:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)

        print("", file=sys.stderr)
        print("Expected format:", file=sys.stderr)
        print("  <type>(<scope>)!: <subject>", file=sys.stderr)
        print("  <type>(<scope>): <subject>", file=sys.stderr)
        print("  <type>!: <subject>", file=sys.stderr)
        print("  <type>: <subject>", file=sys.stderr)

        print("", file=sys.stderr)
        print("Examples:", file=sys.stderr)
        print("  feat(auth): Add password reset flow", file=sys.stderr)
        print("  fix(api)!: Rename user identifier field", file=sys.stderr)

        print("", file=sys.stderr)
        print("Allowed types:", file=sys.stderr)
        print(f"  {', '.join(sorted(ALLOWED_TYPES))}", file=sys.stderr)

        print("", file=sys.stderr)
        print("Length limits:", file=sys.stderr)
        print(f"  header <= {HEADER_MAX}", file=sys.stderr)
        print(f"  subject <= {SUBJECT_MAX}", file=sys.stderr)
        print(f"  body lines <= {BODY_LINE_MAX}", file=sys.stderr)
        print(f"  footer lines <= {FOOTER_LINE_MAX}", file=sys.stderr)

        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
