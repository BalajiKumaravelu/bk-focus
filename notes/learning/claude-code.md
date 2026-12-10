# Claude Code

What I've learned about using Claude Code, most useful first.

## Everyday workflow
1. Start a session with the repo selected.
2. Describe the goal plainly, with context: who it's for, what "done" looks like.
3. Claude works on a branch, tests, then opens a pull request.
4. Review the **Files changed** tab on GitHub, ask for adjustments, then merge.

## Good requests
- Specific: "Add a `/products` page that returns JSON, with tests" beats "improve the app".
- Ask for an explanation any time: "walk me through that".
- Start small, look at the result, then build on it.

## GitHub setup
- Link GitHub to Claude, then install the **Claude GitHub App** on each account or organization whose repos Claude should use.
- If the app has access to *selected repositories* only, add each new repo to its list.
- I can't create repos in an organization unless an owner allows it.

## Analytics (lines accepted)
- Counts lines Claude writes into files with its file-editing tools, once accepted.
- Doesn't count: code I type myself, rejected edits, chat answers, docs in Claude Sheets/Docs.
- Updates about a day later. It measures usage, not value.

## Safety
- Never commit passwords or API keys. Use a `.env` file that git ignores, and an `.env.example` with placeholders.
- If a secret was committed, revoke it: deleting the file doesn't remove it from history.
- Public repos are visible to everyone; company work belongs in company repos.
