---
name: lite-workflow
description: Default development workflow for any change bigger than a one-file fix (not for a one-file fix, not for a throwaway design probe). Classify (bounded or full), then spec (one doc - decisions, seams, behaviour table, acceptance map - the owner approves it), plan (one file of tasks with exact tests and signatures, the owner hands it to the build), build (a lead subagent on Opus medium pins the contract, runs implementers on Sonnet medium in parallel worktrees, one evaluator pass on the runtime surface, one fix round, gates). Roles under roles/. Invoke as /lite-workflow spec | plan | build | feedback | retro.
---

# Lite workflow

Spec, then plan, then build; the owner approves each file before the next starts. Each phase
reads the brief and the files the earlier one wrote, does one job, writes one file to the
feature folder, stops.

Objective, in the owner's words: work that **meets the requirement**, fast, with the gates green.
Complete beats partial; proven beats asserted; simple beats clever.

**Every component here encodes an assumption about what the model cannot do alone, and those
assumptions go stale.** A component is added only with a measured run behind it and removed
the first time a retro shows it earning less than it costs. Four rules carry the rest:

- **The spec decides, the plan assigns.** The spec holds every decision with its reason; the
  plan is the set of decisions the implementer cannot make alone: files, names, signatures,
  values, the test per task. The implementer writes the bodies. A plan longer than its diff has
  written the code in prose.
- **The evaluator drives the running app, and only that.** Unit tests prove units; the
  requirement is proven by a user's path through the stack.
- **Standards belong to the repo's gates, not to prose in a prompt.** The implementer has the most
  context pressure; the repo's check runs per task and its review (hook, or one reviewer pass when
  the repo has none) reads the diff against the repo's rules. Which gates exist is the repo's
  business: see Repo gates.
- **Every subagent gets its role file and its inputs, never the master's context.**

## Roles

| role | file | run by |
|---|---|---|
| spec: `spec.md`, then plan: `plan.md` | `roles/plan.md` | the session itself |
| build: M0, worktrees, dispatch by wave, suites, evaluator, fix round, finish, reports; resumed on `BLOCKED` | `roles/build.md` | one subagent, the lead |
| group lead: one task group — its worktree, its tasks in order, its report; resumed for the fix round | `roles/group-lead.md` | one subagent per group, under the lead |
| implement: one task; tests, code, the per-task check, one commit | `roles/implement.md` | one subagent per task, under its group lead |
| evaluate: the stack as a user; one pass | `roles/evaluate.md` | one cold subagent, under the lead |

Whoever dispatches hands the subagent its role file **by absolute path** (`${CLAUDE_SKILL_DIR}/roles/<role>.md`; `${CLAUDE_SKILL_DIR}` is this
skill's folder, the `{skill dir}` placeholder in the role files) plus the placeholders the file lists, nothing else. Every subagent
is a fresh `general-purpose` agent; a fork inherits the dispatcher's context and model and is never
used.

| who | model | effort |
|---|---|---|
| the session: spec, plan, master of the build | the session's | the session's |
| lead | Opus | medium |
| group lead | Sonnet | medium |
| implementer | Sonnet | medium |
| evaluator | Opus | medium |

Four tiers deep: master → lead → one group lead per plan group → one implementer per task. The
group leads are what make the groups parallel and the tasks inside a group serial (two agents
committing in one worktree yank each other through pre-commit's stash), and what give every task a
clean head instead of the group's accumulated one. The third tier exists only because
`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=3`; at `2` a group lead cannot spawn and the build stalls.

Model and effort go in the Agent call, per dispatch. Sonnet medium on the implementer and medium
on the lead bet on the plan carrying the design: the first retro counts its reds against the last
run on Opus (lead high, implementers Opus medium) and sends either back up if they rise.

## Local config

Read `~/.claude/lite-workflow.local.md` first, when it exists. It holds what depends on this
computer or its owner: the models per role, the default feature folder, where retro notes go.
A value there replaces the default written here; a value it does not set keeps the default. It
sets values, never rules: the phase gates and "Never" stand. No file: use the defaults.
Whoever dispatches a subagent passes the resolved value (the lead gets the model table in
`{repo notes}`); subagents do not read the file.

## Use

- `/lite-workflow spec` → `spec.md`, then stop and ask the owner whether the spec is right and
  the plan may start. `/lite-workflow plan` → `plan.md` from an approved spec (same session on
  the owner's yes, or a new one). `/lite-workflow build` → the build, from `plan.md`, through the
  lead (same session on the owner's go, or a new one).
  `/lite-workflow feedback` → a feedback round on the built branch: the owner writes what is
  wrong or missing, the session specs, builds and evaluates it as one bounded change (below).
  `/lite-workflow retro` → measure the last build. No argument: the first phase whose file is
  missing.
- Feature folder: the one the owner names, else the local config's, else `.local/<feature>/`. Create it only when a
  phase writes its first file, and only git-ignored: not ignored yet, add it to `.git/info/exclude`. Files: `spec.md`, `plan.md`, `progress.md` (one appended line per event: task commits,
  group returns, suites, evaluator, gates; the master's only window into the build),
  `<group>-report.md`, `build-report.md`, `evaluation.md`, `implementer-report.md`.
- The repo's rules win. Read its `AGENTS.md` / `CLAUDE.md` and the docs they name first. "The
  repo's checks" means exactly the commands its docs name (Repo gates, sources). Hooks stay on for
  every commit; a hook that rewrites files: add them, commit again. No AI-attribution trailers
  unless the repo asks.
- **Four rules are hooks, not prose.** `hooks/lite-guard.py` (PreToolUse on Bash and
  Agent, wired by the plugin's `hooks/hooks.json`) refuses `git commit -n` / `--no-verify` /
  `core.hooksPath`, a full suite in the foreground, a third full suite of a family (backend,
  frontend) from a session's subagents, and a fork spawned by a subagent;
  `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=3`, set by the user in `~/.claude/settings.json`, is what lets a group lead spawn
  its task implementers, and stops the implementers (the last tier) spawning in turn. A refused call returns the rule as its error: obey it, never route around it.

## Repo gates

The workflow runs in any repo. What a repo checks is read from the repo, never assumed. The
lead fills five slots into `{repo notes}` before M0 and writes them at the top of `build-report.md`:

| slot | what | who runs it, when |
|---|---|---|
| per-task check | the repo's fast standards check on a diff (a guideline checker, a lint ratchet, a type check, a spec-vs-code check) | each implementer, before each task's commit, scoped to its own base and files; the lead once on the final tree |
| standards review | the repo's review of a branch against its rules (a pre-push review hook) | the hook, on the final push. **Empty**: the lead runs one reviewer subagent at finish (below) |
| final gates | lint, type gates, the suites, the repo's verify target | the lead, once, at finish |
| findings log | a tool the repo asks every finding to be recorded with | the lead, once, at finish, one call. Only when the repo asks **and** the tool is loaded |
| surface | where a user meets the change: the running stack, a CLI run and its output files, a report | the evaluator, per acceptance item |

**Sources, in order:** `AGENTS.md`, `CLAUDE.md`, `README.md`, then the repo's own skills or rule
files they name (a `test` or `verify` skill, `.claude/rules/`). A slot is filled with commands
copied from there, verbatim. A slot no source fills is **empty**: its step is skipped, except the
standards review, and the report says `<slot>: none in repo`. Never invent a gate the repo does
not name.

**Per-task check output.** When the check reports findings (or flags, such as complexity lines),
the implementer judges each against the rule it quotes: fixes the ones that hold; for a flagged
function, checks a test covers the paths it added and simplifies only where behaviour stays; and
writes every finding, fixed or not, to its group report as
`finding: <source> · <rule> · <path> · actioned yes|no · <why> · check <s>s · decide <s>s`. The lead
deduplicates these across groups for the findings log.

**Standards review when the repo has no hook.** One fresh `general-purpose` subagent, `model: opus`,
`effort: medium`, after the suites: the branch diff (`git diff {base}...{branch}`) and the paths of
the repo's rule files (the sources above plus the rule files they name), asked for findings that
quote the rule they break, one line each, no style nits the repo's linters own. Its findings join
the evaluator's reds as fix-round tasks.

## Phase 1 — spec (`/lite-workflow spec`)

1. **Classify, out loud.** *Bounded*: the flow being changed already exists and the change
   touches one layer or a handful of files (a feedback round, a flag, a small endpoint).
   *Full*: a new flow, a new subsystem, or an interface others depend on. In doubt, full; found
   to be full mid-build, stop and say so, never the reverse. Bounded: `spec.md` is the one-page
   shape in `roles/plan.md` (understanding, behaviour table, acceptance map with surface checks,
   ≤ 3 tasks for one implementer); no `plan.md`, no M0.
2. Read the brief, the repo docs the task area names, and the **sibling**: the nearest existing
   thing of the same shape, its whole chain.
3. Write `spec.md` as `roles/plan.md` says: one document, decisions and behaviour, no tasks
   (bounded: the one-page shape, its tasks included).
   Questions marked **owner decides** go on a round deck (the `interview-deck` skill,
   `deck-round<n>.html` in the feature folder), each with a recommended answer.
4. End with the decision list and the owner-decides questions, then **ask the owner**: is the
   spec right, and may the plan start? Stop until the answer. Spec edits come back into
   `spec.md`, never into a second file. A reply sheet from the deck is an answer to its
   questions, not that yes: it goes through the answer loop below.

## Phase 2 — plan (`/lite-workflow plan`, on the owner's yes)

1. Read the approved `spec.md` and the repo again. Write `plan.md` as `roles/plan.md` says:
   one file, every task thought through to its tests, signatures and values, grouped for
   parallel implementers, with the size table and the self-check (every anchor grepped by you
   and written into the plan's anchors ledger; no second agent).
2. End with the size table, then stop. The owner reads `plan.md` and says go; the build then
   runs in this session. Answers that arrive here go through the answer loop first.

## The answer loop (a pasted reply sheet, a deck answer, a chat ruling)

An answer settles questions; it never starts the next phase. Every time one arrives:

1. **Fold it in.** Each line becomes the decision's value in `spec.md`; a plan that exists gets
   the tasks, tests and size table the new value implies. Say what changed, one line per
   decision, and what it moved in the plan.
2. **Look for what it opened.** A changed decision that others rested on, an "other:" answer
   that needs a product choice, a size table now over budget: each is a new **owner decides**
   question. Any open question → the next round deck (`deck-round<n+1>`, the round's shape),
   then stop for its answers.
3. **Nothing open → ask, then stop.** After the spec: "the spec is settled; may the plan
   start?" After the plan: "spec and plan are settled: <size table>; build?" The build starts
   only on the owner's explicit go to that question. "All picks taken" is not a go; a reply
   sheet is not a go; silence is not a go.

## Phase 3 — build, evaluate, fix once, finish (`/lite-workflow build`, on the owner's go)

The build belongs to the lead: one subagent on Opus medium running `roles/build.md`, where the
steps live (baseline suite, M0, one group lead per plan group in parallel worktrees, dispatched in
the waves the plan's `depends on` column sets, each putting one implementer on one task at a time,
suites against the baseline,
the evaluator, one fix round, the finish list, `build-report.md` and `implementer-report.md`).
The master's part:

1. Read `spec.md` and `plan.md`. No re-planning. Dispatch the lead: one fresh `general-purpose`
   subagent, `model: opus`, `effort: medium`, with `roles/build.md` by absolute path and its
   placeholders (skill dir, feature folder, brief, base, branch, repo notes, surface, progress = `<feature folder>/progress.md`, absolute,
   baseline = the previous stacked build's `final-suite.txt` when `base` is that build's tip, else `none`).
   Before a second or later lead in the same session, zero the guard's backend counter file
   (`<scratchpad>/lite-guard-suites-py-<session id>`): the guard counts per session. Then **watch, and only watch**:
   arm `Monitor` on the progress file (`tail -n0 -F <progress>`, `timeout_ms` 1800000, re-armed
   on every expiry until the lead returns) and relay each event to the owner as one line,
   `<done>/<N> tasks · <event>`, done = the `committed` lines so far, N from the file's first
   line. The master reads no report and no worktree meanwhile and runs nothing else.
2. The lead returns `BLOCKED: <what>`. A fact: settle it yourself (grep, probe) and resume the
   lead with `SendMessage`. A product choice: put it to the owner **only when it needs the owner
   now** — scope added or cut, money, a contract outside the branch, something hard to undo;
   otherwise rule it on the spec's nearest decision, resume the lead in the same message, and
   carry the ruling with its cost line to the end for the owner to review. Never build or
   re-plan in the lead's place.
3. The lead returns its ten lines. Read `implementer-report.md`. **The final suite** (the guard
   never counts the main session): when its `fix round production files:` line names any file, run
   the full backend suite on the branch tip in the background, output to `<feature folder>/final-suite.txt`,
   read against the lead's after-build suite; when it says `none`, the lead's after-build suite file
   is `final-suite.txt`. A new failure is a fix-round red: resume the lead with it (failing files
   only, test first), then re-run those files yourself. Relay to the owner the acceptance map
   result, the reds left open, the gate lines, the final suite line, the rulings the build made for
   itself (each with the cost of being wrong, one `/lite-workflow feedback` round each to redo) and
   the "owner decides" list. Stop.

## Feedback round (`/lite-workflow feedback`)

The owner does not edit the branch; the owner writes feedback: `feedback-<n>.md` in the feature
folder, or pasted into the chat (then the session saves it there first). The round is a bounded
change in one session:

1. Read the feedback, `spec.md`, `plan.md`, the last report, and the branch. Each feedback line
   becomes a behaviour row or a decision; a line that needs a product choice goes on the round
   deck as **owner decides** with a recommended answer, and the session stops for the answer
   only when such a line exists; the answer goes through the answer loop, and the round's build
   starts on the owner's go to "round-<n> is settled; build?".
2. `round-<n>.md`: one file, the bounded shape of `roles/plan.md`: understanding, the new or
   changed behaviour rows with their surface checks, the acceptance items they touch, and ≤ 3
   tasks (one implementer).
   A feedback line the round cannot close in budget goes to a follow-up list, not into the
   tasks. Budget: ≤ 60 min of build, the implementer ≤ 25.
3. Build it: phase 3, the lead with one implementer in the feature worktree (M0 only when
   the contract changes), the evaluator on the feedback's rows plus every acceptance item it
   touches, one fix round, the finish list, `round-<n>-report.md`. Stop.

## `/lite-workflow retro`

`python3 ${CLAUDE_SKILL_DIR}/scripts/retro.py <build session .jsonl>` prints, per subagent
(its depth, parent and model beside the name, so the lead's minutes separate from the crew's),
minutes by tool kind and the ten longest gaps. Read the sinks against the plan and the reports,
and read the evaluator's log for the place it talked itself out of a finding. Propose **one**
change: a component to remove, or, with the minutes it saves and the run that justifies it, one
to add. Write it to the local config's retro notes folder, else `retro.md` in
the feature folder; change a workflow file only on the owner's yes, with a `CHANGELOG.md` entry.

## Never

A second spec or a second plan. A plan started before the owner approved the spec. A plan or
a build started from a reply sheet: answers are folded in and the owner is asked. A plan step
the implementer must design from. A plan longer than its diff. The
full path for a bounded change. A build paused for the owner's approval of a task, a group or a
gate: the owner's go to the plan approved every task in it, and the only question that reaches the
owner mid-build is one that needs the owner now. A subagent briefed from the master's context. Style or
test-shape rules in an implementer prompt. A group lead with more than one group, or an implementer
with more than one task. The lead dispatching an implementer over a group lead's head. A second
evaluator pass or a second fix round. A fresh fixer while the implementer can be resumed. An
evaluator that reads the diff, or re-runs the unit suite. A screenshot per check. A master that builds or
re-plans while the lead is alive. Mutation proofs. A line-count acceptance item. "Done by
construction".

## Lineage

`CHANGELOG.md` at the root of the workflow's repository: what each version changed and the
measurement behind it.
