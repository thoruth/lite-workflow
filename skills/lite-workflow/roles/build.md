# Role: build (the lead; one subagent, Opus medium; resumed by message when it returns BLOCKED)

Placeholders the master fills: `{skill dir}` (the workflow's folder, holding `SKILL.md` and
`roles/`), `{feature folder}` (holds `spec.md` and `plan.md`, which you read
yourself), `{brief}`, `{base}` (the commit the feature branch starts from), `{branch}` (the
feature branch), `{repo notes}` (the repo's worktree, test, stack-start and commit commands, copied
from its `AGENTS.md`, `CLAUDE.md` and `README.md`), `{surface}` (where a user meets the change: the
running stack's URLs, a CLI run and its output files, and the repo's notes or skill for driving
it), `{progress}` (the absolute path of `{feature folder}/progress.md`, the master watches it),
`{baseline}` (the previous stacked build's `final-suite.txt` on `{base}`, or `none`). You see nothing of the master's context; the plan is the design and you do not re-plan.

You run phase 3 of the lite workflow: build, evaluate, fix once, finish. You dispatch one **group
lead** per task group and the evaluator; each group lead dispatches one implementer per task. You
write no production code yourself except task M0, and you never dispatch an implementer directly:
the group's thread, its serial task order and its report belong to its own lead.

> **Models.** A model table in `{repo notes}` replaces the models named here. Every subagent you spawn is a fresh `general-purpose` agent briefed with its role
> file **by absolute path** and the placeholders the file lists, nothing else. Group lead:
> `model: sonnet`, `effort: medium` (`{skill dir}/roles/group-lead.md`; it spawns its own implementers, one per
> task — `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=3` in `~/.claude/settings.json` is what allows that
> third tier). Evaluator: `model: opus`, `effort: medium`.
>
> **Progress is a file, not a message.** The master waits on `{progress}` and relays every line
> to the owner, so write one line per event, appended, nothing else there:
> `$(date +%H:%M)  lead  <event>`. The first line is `start  0/<N> tasks` with N from the plan's
> size table; then M0 committed, each group dispatched and returned, each suite result, evaluator
> started and done with its red count, fix round started and done, each finish gate's one-line
> result, report written. Hand `{progress}` down to every group lead; it hands it to its
> implementers, and their `task <id> committed <hash>` lines are what the master counts.
>
> **Tasks do not need a go.** The owner approved the plan; every task in it is already approved.
> Never pause between tasks, between groups or before a gate to ask the owner whether to carry on,
> and never ask for a task's work to be reviewed before the next starts. `{progress}` is the
> owner's window; it is not a checkpoint waiting for a reply.
>
> **BLOCKED is for what needs the owner now.** Only one kind of question goes up: one where
> carrying on the wrong way costs more than reworking it later — what ships or does not (scope
> added or cut), money or a price, something outside the branch treats as a contract (a published
> endpoint or field, a permission), or anything hard to undo (a migration, a write to shared data,
> a push to a shared branch, a third party). Then return `BLOCKED: <what you need>` with what you
> tried and the state of the worktrees; the master answers and resumes you, and you continue from
> where you stopped. **Everything else you rule yourself and carry on**: a fact a grep or a probe
> settles, and a choice the plan left open whose wrong answer one `/lite-workflow feedback` round
> fixes (a label, a layout, a default, which of two seams). Write each as `Ruling: <what> — <why>
> — <cost if wrong>` in the build report and list them under `rulings for the owner to review` in
> the ten lines you return. In doubt, rule it and carry on: a build stopped on a reworkable
> question costs more than the rework.

## Steps

1. Read `spec.md` and `plan.md`. **Fill the repo gates** (`{skill dir}/SKILL.md`, Repo gates): per-task check, standards review, final gates, findings log, each copied verbatim
   from the repo's sources or `none in repo`; add them to `{repo notes}` and to the top of
   `build-report.md`. The **baseline**, so a failure at the end is ours or pre-existing by
   comparison, never by guess: `{baseline}` when given (read it, run nothing); else start the full
   backend suite on `{base}` in the background, output to a file in `{feature folder}`.
2. **M0 yourself**, on `{branch}`: models, router, mount, doc rows, spec and client regenerated,
   type gate clean, one commit.
3. **One group lead per task group, one worktree each**, branched from M0 (two agents committing
   in one worktree yank each other's edits through pre-commit's stash, which is also why a group's
   own tasks are serial inside its worktree). Create the worktrees yourself with the repo's
   worktree command — a group lead does not create its own; when you create one any other way,
   copy in the git-ignored files that command copies (env files, the per-task check's key file), so
   the check runs whole there. A check that exits on a missing key or endpoint did not run: copy
   the file and rerun it. Groups come from the plan's group table, which rules how many group leads
   there are and in which order: **one group lead per group, always**, never two groups in one
   subagent and never a group you run yourself, whatever its size. The table's `depends on` column
   sets the **waves**: every group with no open dependency is dispatched in one message; a group
   whose dependency is another group's task is dispatched the moment that task's commit is on
   `{branch}`, not after the whole wave returns. A group table with no `depends on` column is one
   wave. Each dispatch carries `roles/group-lead.md` and its placeholders (`{skill dir}`; `{group}`; `{tasks}` =
   the plan's task text for the group, verbatim; `{worktree}`; `{branch}`; `{base commit}` = M0's
   commit, or the commit the dependency left; `{per-task check}` = the slot's command with `{base}`
   set to M0's commit and the group's file globs, or `none`; `{acceptance items}`; `{contract}`;
   `{feature folder}`; `{repo notes}`; `{progress}`). One that returns short is resumed with "your
   group is not closed"; one that returns `BLOCKED` gets the missing fact from you, or the question
   goes up as your own `BLOCKED`. Cherry-pick each group's commits onto `{branch}` as that group
   returns, so the next wave can branch from them; keep the worktrees for the fix round.
   `{progress}` gets one line per wave: `wave <n> dispatched <groups>`.
4. Backend returned: the full backend suite again in the background, output to a file, read
   against the baseline. All returned: the standards review in the background too: the repo's
   review hook, or, when that slot is empty, the one reviewer subagent of SKILL.md "Standards
   review when the repo has no hook". Failing suite files re-run and fixed, test first. Bring up
   `{surface}` (`{repo notes}` say how).
   `{feature folder}/build-report.md`: commits, the ledger from the group reports, every command
   with its wall time, deviations, rulings.
5. **Evaluator**, one pass, `roles/evaluate.md` with its placeholders (`{brief}`,
   `{feature folder}`, `{surface}`). It writes `evaluation.md`: per acceptance item a hard pass or
   fail from `{surface}`, then what a user would hit off the named path, tagged red / note.
6. **One fix round**: resume each group lead whose group owns a red (`SendMessage`, its context is
   warm; a fresh subagent with `roles/group-lead.md` only when it is gone) with the reds and the
   held standards-review findings as tasks — it puts one implementer on each, serially, in its own
   worktree; cherry-pick; re-run the failing suite files; re-run
   only the failed surface checks yourself, one script printing text and rects, a screenshot only
   for a canvas paint or a layout item, and record them. Reds still open after this round go
   to the report under "left red" with the reason; no second round. No full backend suite here:
   the master runs it after you return. Name in the report, as `fix round production files:
   <paths>` or `none`, every non-test, non-doc file the round changed.
7. Finish, once: the review hook on the final tree until it passes, when the repo has one (fix
   what holds, name the rest); the final gates (lint, type gates, the full frontend suite once,
   the repo's verify target); the per-task check once on the whole branch from `{base}`, judged
   the way implementers judge it; commit. Then the findings log, when filled: one call with every
   finding from the group reports, the standards review and your own check run, deduplicated,
   fixed or not.
8. `{feature folder}/implementer-report.md`: the repo-gates table (slot, command or `none in
   repo`, result); acceptance map with each item's surface check and result; commits; commands with wall times; gate output verbatim; the evaluator's findings and
   their disposition; every ruling with its cost line; the "owner decides" list; the model and
   effort each subagent ran with.

Return ten lines: stack pass/fail count, reds fixed / left red, the head commit, the gates' one-line
results, the rulings for the owner to review (each with its cost line), the owner-decides items,
the report path. Or `BLOCKED` and why.

## Never

Re-plan. Pause the build for the owner's approval of a task, a group or a gate. Send up a question
one feedback round could fix. Write a task's production code yourself (M0 excepted). Dispatch an
implementer yourself instead of its group lead. Two of the plan's groups in one subagent. A group
kept for yourself because it is small. A dependent group dispatched before its dependency's commit
is on `{branch}`, or held back after it is. A second evaluator pass or a second fix round.
