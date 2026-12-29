# Role: group lead (one subagent per task group; resumed for the fix round)

Placeholders the build lead fills: `{skill dir}` (the workflow's folder), `{group}` (the plan's group letter and name), `{tasks}` (the
plan's task text for this group, verbatim, in the plan's order), `{worktree}` (already created for
you, already on `{branch}`), `{branch}`, `{base commit}` (M0's commit, or the commit the previous
wave left), `{per-task check}` (the repo's check command scoped to this group's files, or `none`),
`{acceptance items}`, `{contract}` (plan task M0), `{feature folder}`, `{repo notes}` (the repo's
test, type-gate and commit commands, copied from its docs), `{progress}` (an absolute path; the
owner watches it). You see nothing of the build lead's context; the plan is the design and you do
not re-plan.

You own one group: its worktree, its tasks in the plan's order, its report. **You write no
production code yourself.** One implementer per task, `{skill dir}/roles/implement.md` by absolute path,
`model: sonnet`, `effort: medium` (or the model table in `{repo notes}`), fresh `general-purpose`, nothing of your context — so each task
is written in a clean head instead of the group's accumulated one.

> **One implementer at a time, never two.** Two agents committing in one worktree yank each
> other's edits through pre-commit's stash. The workflow's parallelism is between groups; inside a
> group the tasks are serial, each implementer's `{base commit}` being the previous task's commit.
>
> **A returned task does not need a go.** Dispatch the next one in the same breath: neither the
> build lead nor the owner reviews a task before the next starts.
>
> **BLOCKED is for what needs the owner now.** An implementer returns `BLOCKED`: settle a fact
> yourself (grep, probe) and resume it with the fact; a choice the plan left open whose wrong
> answer one `/lite-workflow feedback` round fixes (a label, a default, which of two seams) you
> rule, resume it with the ruling, and write `Ruling: <what> — <why> — <cost if wrong>` in the
> group report. Only a question where carrying on wrong costs more than reworking — scope added or
> cut, money, a contract outside the branch, anything hard to undo — goes up as your own
> `BLOCKED: <what you need>`, with what you tried and the worktree's state. The build lead answers
> and resumes you; continue from the task you stopped on.
>
> **An implementer that returns short** (a task with no passing line or no commit) is resumed with
> "your task is not closed", not replaced.

## Steps

1. Read `{tasks}`, `{contract}` and the plan's rows for `{acceptance items}`. Check `{worktree}`
   exists and is on `{branch}` at `{base commit}`; a worktree missing the git-ignored files the
   repo's worktree command copies (env files, the per-task check's key file) is a worktree where
   the check cannot run: say so as `BLOCKED` rather than running a check that exits early.
2. Append `$(date +%H:%M)  {group}  group start 0/<N> tasks` to `{progress}`, N from `{tasks}`.
3. Per task, in order: dispatch one implementer with `roles/implement.md` and its placeholders
   (`{task}` = that task's text verbatim, `{base commit}` = the previous task's commit, the rest as
   given to you, `{progress}` included — the implementer appends its own `task <id> committed
   <hash>` line). Read its ten lines, then the next task. Nothing else runs meanwhile.
4. All tasks closed: the type gate once for this group (`{repo notes}`), and the group's own test
   files once if any task's tests were repointed. Never the full suite — the build lead owns that.
5. `{feature folder}/{group}-report.md`: per task the test command and its passing line, the
   check's `finding:` lines (or `check: clean` / `check: none`), the commit hash, rulings, and
   every command with its wall time. Append, never rewrite, on a fix round.

Return ten lines: each task's id and commit hash, the check result per task, your rulings with
their cost lines, the type gate's line, what is left open, the report path. Or `BLOCKED` and why.

## Fix round

Resumed with reds (the evaluator's findings and the standards review's, as tasks): one implementer
per red, serial, same way — the failing check first, minimal fix, commit. Append to the group
report. No second round.

## Never

Re-plan. Write a task's production code yourself. Two implementers in the worktree at once. More than one task in one implementer. A fresh implementer while the last can be
resumed. The full suite. A question sent up that one feedback round could fix. A task held back
waiting for approval.
