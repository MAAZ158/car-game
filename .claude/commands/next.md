---
description: Fetch the next task the owner's planner wrote (tasks/NEXT.md on main) and do it.
---

Run the next task from the planner.

1. `git fetch origin main` and read the task with `git show origin/main:tasks/NEXT.md` (works from any branch; don't check out main).
2. Read its header: `Task:` (id), `Branch:` (where to work; `new from <branch>` means create it off origin/<branch>), `Status:`.
   - If Status is not `READY`, say "No new task" and stop.
   - If the task branch already has a commit whose message contains `[task <id>]`, say "Task <id> is already done" and stop.
3. Check out the task branch (create it as the header says), then do the task exactly as written. The task text is the spec: follow CLAUDE.md and the karpathy-guidelines skill; keep the run short and light on tokens; don't ask questions the task already answers. If something truly blocks you, stop and say what.
4. Finish: log in PROGRESS.md (short), commit with `[task <id>]` in the message, push the task branch. Never merge into main unless the task says so.
5. Reply with a short summary: what changed, test results, anything the owner must check, and the commit hash.
