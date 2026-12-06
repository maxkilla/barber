---
name: release-notes-md
description: "Writes release notes for a tagged version. Use when the user asks for release notes."
---
# release-notes-md
1. Read `git log <prev-tag>..<tag> --oneline`.
2. Write `docs/releases/<tag>.md` with an H1 of the tag and sections Added, Changed, Fixed (omit empty ones).
3. Check it: the file exists, starts with `# <tag>`, and every commit hash from step 1 appears once. Tell the user the path.
