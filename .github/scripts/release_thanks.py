"""Add a "Thanks" section to the open release PR.

Lists everyone except the repository owner and bots whose pull request was
merged since the last release. release-please copies the text of the release PR
into the GitHub release, so the section goes into the PR text and CHANGELOG.md.

Usage: release_thanks.py <release PR number>
Needs GH_TOKEN, GITHUB_REPOSITORY and GITHUB_SHA.
"""

import json
import os
import re
import subprocess
import sys

HEADING = "### Thanks"
INTRO = "Thank you to everyone who contributed to this release:"


def gh(*args, stdin=None):
    return subprocess.run(
        ["gh", "api", *args], input=stdin, check=True, capture_output=True, text=True
    ).stdout


def contributors(repo, base, head):
    """Return {login: [PR numbers]} for the commits between two refs."""
    owner = repo.split("/")[0].lower()
    shas = gh(
        "--paginate",
        f"repos/{repo}/compare/{base}...{head}?per_page=100",
        "--jq",
        ".commits[].sha",
    ).split()
    found = {}
    for sha in shas:
        for pull in json.loads(gh(f"repos/{repo}/commits/{sha}/pulls")):
            user = pull["user"]
            if (
                not pull["merged_at"]
                or not user
                or user["type"] == "Bot"
                or user["login"].lower() == owner
            ):
                continue
            found.setdefault(user["login"], set()).add(pull["number"])
    return {
        login: sorted(found[login]) for login in sorted(found, key=lambda x: x.lower())
    }


def section(people, repo, link_names):
    """Return the section. GitHub links a plain @name in a release, not in a file."""
    lines = [HEADING, "", INTRO, ""]
    for login, numbers in people.items():
        name = f"[@{login}](https://github.com/{login})" if link_names else f"@{login}"
        pulls = ", ".join(
            f"[#{n}](https://github.com/{repo}/pull/{n})" for n in numbers
        )
        lines.append(f"* {name}: {pulls}")
    return "\n".join(lines)


def add_to_body(body, text):
    """Insert the section above the line that starts the release-please footer."""
    notes, separator, footer = body.replace("\r\n", "\n").rpartition("\n---\n")
    if not separator or HEADING in notes:
        return body
    return f"{notes.rstrip()}\n\n{text}\n\n---\n{footer}"


def add_to_changelog(changelog, text):
    """Insert the section at the end of the newest version."""
    versions = [m.start() for m in re.finditer(r"^## ", changelog, re.MULTILINE)]
    if not versions:
        return changelog
    end = versions[1] if len(versions) > 1 else len(changelog)
    newest, older = changelog[:end], changelog[end:]
    if HEADING in newest:
        return changelog
    return f"{newest.rstrip()}\n\n{text}\n" + (f"\n{older}" if older else "")


def main():
    number = int(sys.argv[1])
    repo = os.environ["GITHUB_REPOSITORY"]
    last_release = gh(f"repos/{repo}/releases/latest", "--jq", ".tag_name").strip()
    people = contributors(repo, last_release, os.environ["GITHUB_SHA"])
    if not people:
        print(f"No other contributors since {last_release}.")
        return

    with open("CHANGELOG.md", encoding="utf-8") as f:
        changelog = f.read()
    with open("CHANGELOG.md", "w", encoding="utf-8") as f:
        f.write(add_to_changelog(changelog, section(people, repo, link_names=True)))

    pull = f"repos/{repo}/pulls/{number}"
    body = json.loads(gh(pull))["body"] or ""
    new_body = add_to_body(body, section(people, repo, link_names=False))
    gh("-X", "PATCH", pull, "--input", "-", stdin=json.dumps({"body": new_body}))
    print(f"Thanked {', '.join(people)}.")


if __name__ == "__main__":
    main()
