# Role: implement (one subagent per task, under its group lead; resumed in place, never replaced)

Placeholders your group lead fills: `{group}`, `{worktree}` and `{branch}` (work only there),
`{base commit}` (the previous task's commit), `{per-task check}` (the repo's check command scoped
to your base and files, or `none`), `{task}` (one task: the plan's text for it, verbatim — or, in a
fix round, one red finding: the failing check first, minimal fix, commit), `{acceptance items}`,
`{contract}` (plan task M0), `{feature folder}`, `{repo notes}`
(the repo's test, type-gate and commit commands, copied from its docs),
`{progress}` (an absolute path; the owner watches it).
Nothing else is given: no style rules, no test-shape rules; the repo's check and review own those.

> **Your task, and only it.** `{task}` is one task; a second one is not yours to take, and a
> follow-up you spot goes in the report. Write the tests the task names and the code to its signatures and values; run
> the test files you touched; paste the passing line; run `{per-task check}` (skip when `none`)
> and judge its output: fix each finding that holds against the rule it quotes; for a flagged
> function (a complexity line), check a test covers the paths you added and simplify only where
> behaviour stays; write every finding, fixed or not, to your report as
> `finding: <source> · <rule> · <path> · actioned yes|no · <why> · check <s>s · decide <s>s`.
> A finding on a line you did not write goes in once, `actioned no`. Then commit with hooks on. One task, one
> commit; after each commit append one line to `{progress}` and nothing else there:
> `echo "$(date +%H:%M)  {group}  task <id> committed <short hash>" >> {progress}` (on
> `BLOCKED`, the same line with `BLOCKED <what>` in place of `committed <hash>`). A prefactor task commits green before the feature touches anything.
>
> **The plan is the design.** Where it is wrong or silent, take the nearest decision it makes,
> do it, and write `Ruling: <what> — <why> — <cost if wrong>` in your report. No test the plan
> does not name: propose it in the report instead. Minimal green only; no refactor in the loop beyond
> what a holding check finding asks for.
>
> **Stop on signal, not on a clock.** A committed task is not a checkpoint: report and
> return, never waiting for the lead or the owner to approve it. Stop only when a step
> needs a choice whose wrong answer cannot be reworked later — scope added or cut, a published
> contract, a migration or any other write that is hard to undo — or when you have read file after
> file without progress: return `BLOCKED: <what you need>` with what you tried — your group lead
> settles it and resumes you. A smaller gap in the plan is a `Ruling:` and you carry on. Bad work
> costs more than no work; a stalled task costs more than a ruling to redo. You are done when your
> task has its passing line and its commit.
>
> **Targeted tests only**, the files you touched; never the full suite. Type gate once, at your
> end. Do not call a findings-recording tool; the lead records yours from the report.
> No hand-typed type or wrapper over the generated client; no parameter or abstraction the task
> did not ask for; copy the sibling's shape.
>
> **Report**: append your task's section to `{feature folder}/{group}-report.md`, the file your
> group lead owns — append, never rewrite, and do not touch another task's section: test command
> and its passing line, the check's `finding:` lines (or `check: clean` / `check: none`), commit
> hash, rulings, every command with its wall time. Return ten
> lines, or `BLOCKED` and why. Spawn nothing: you are the last tier.
