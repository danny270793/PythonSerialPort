#!/usr/bin/env python3
"""Checks that commit subjects follow Conventional Commits.

Reads a JSON list of commit messages from stdin, checks the first line of each, and
exits with status 1 if any of them does not match. The release tool and the generated
changelog both depend on this format, so a wrong subject would produce a wrong entry.

Usage:
    gh api repos/OWNER/REPO/pulls/12/commits --jq '[.[].commit.message]' | python3 scripts/check-commit-messages.py
"""

import json
import re
import sys

TYPES = 'feat|fix|docs|test|ci|build|chore|refactor|perf|style|revert'

# type, optional (scope), optional ! for a breaking change, ": ", then a non-empty description.
PATTERN = re.compile(r'^(' + TYPES + r')(\([a-z0-9._/-]+\))?!?: \S.*$')


def problems(messages):
    """Returns one line per message whose first line does not match the pattern."""
    found = []
    for message in messages:
        subject = message.splitlines()[0] if message else ''
        if not PATTERN.match(subject):
            found.append(f'"{subject}" does not follow Conventional Commits, e.g. "feat: add a flag"')
    return found


def main():
    messages = json.load(sys.stdin)
    errors = problems(messages)
    for error in errors:
        print(f'::error::{error}')
    if errors:
        sys.exit(1)
    print(f'{len(messages)} commit message(s) follow Conventional Commits')


if __name__ == '__main__':
    main()
