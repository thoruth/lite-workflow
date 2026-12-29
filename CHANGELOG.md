# Changelog

A rule is added only with a measured run behind it, and removed when it earns less than it costs.

## 18.0.0 (2026-12-29)

First release as a plugin. The rules are those of v18 below, plus:

- Values that depend on the computer moved to `~/.claude/lite-workflow.local.md`.
- Role files take a `{skill dir}` placeholder in place of a fixed install path.
- Role files corrected where they still described the setup before group leads: an implementer has one task, and the build lead owns task M0 and briefs the evaluator.

## v18 (2026-12-22)

- The plan phase reads and does not run. In an A/B of two planners on one spec, planning took 34.1 minutes under v17 and 16.8 under these rules, with comparable plans; 25 of the 34 minutes were waits on suites, timings and type checks.
- Removed v17's "every test command is timed". A suite known to take over 5 minutes, or a harness command with no recorded time, runs once in the finish phase.
- Limit of the evidence: one run per arm, and neither plan was built.

## v17 (2026-12-05)

- From the retro of a 177-subagent session, where about 80 % of agent minutes were waiting. One 75 to 95 minute harness test, run per task, took a build from 130 planned minutes to 8 hours.
- A `depends on` entry names a state the waiting group can read itself.
- Every test command is timed, and one over 5 minutes runs once in the finish phase.

## v16 (2026-11-19)

- Inside the build, nothing waits for the owner. Only a question that needs the owner now goes up as `BLOCKED`; every smaller gap is a ruling with its cost, reviewed at the end.
- Groups are dispatched in waves set by the plan's `depends on` column.
- New group lead role, one per group. `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` goes from 2 to 3 for it.

## v15 (2026-11-12)

- Repo gates: the workflow runs in any repository, reading its checks from its docs.
- A reviewer subagent does the standards review when the repository has no review hook.
- The lead sends the findings log in one batch. `{stack}` became `{surface}`.

## v14

- Four rules moved from prose into the guard hook.
- One-page bounded spec, executed reds, and the anchors ledger.

## v13

- The build lead, the model table, and the retro check that keeps them.

## v12

- Removed components whose assumption about the model had gone stale.
