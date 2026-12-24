# Task pipeline

The owner's planner (Claude in the claude.ai project) writes the next job to `tasks/NEXT.md` on `main` and pushes it.
In Claude Code, type `/next`: it fetches that file from any branch, does the task on the branch the header names,
commits with `[task <id>]` and pushes. No long prompts to paste.

Header format:

```
Task: <id>
Branch: <branch name> | new from main
Status: READY | DONE
```

One task at a time. Finished tasks are found by their `[task <id>]` commit on the task branch.
`/next` is copied once to the user-level commands folder (`~/.claude/commands/next.md`) so it works on every branch.
