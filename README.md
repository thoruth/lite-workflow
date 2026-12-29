# lite-workflow

A Claude Code plugin for any change bigger than a one-file fix. It works in three phases: spec, plan, build. The owner approves each file before the next phase starts.

| phase | command | output |
|---|---|---|
| spec | `/lite-workflow:lite-workflow spec` | `spec.md`: decisions, behaviour table, acceptance map |
| plan | `/lite-workflow:lite-workflow plan` | `plan.md`: tasks with files, signatures and tests |
| build | `/lite-workflow:lite-workflow build` | the branch, `build-report.md`, `evaluation.md`, `implementer-report.md` |
| feedback | `/lite-workflow:lite-workflow feedback` | one bounded round from the owner's written feedback |
| retro | `/lite-workflow:lite-workflow retro` | minutes per subagent, and one proposed change to the workflow |

The skill files write these as `/lite-workflow <phase>`, which is the command when the skill is installed without the plugin.

## Install

The repository is its own marketplace. In Claude Code:

```
/plugin marketplace add https://github.com/thoruth/lite-workflow.git
/plugin install lite-workflow@lite-workflow
```

The guard hook and the retro script need `python3`, standard library only.

If you already have a copy of these skills in `~/.claude/skills/` or the guard in `~/.claude/settings.json`, remove it when you install the plugin. Two copies of the guard count each test suite twice.

## Set up each computer

Two things depend on the computer and are not in this repository.

**Subagent depth**, in `~/.claude/settings.json`. The build uses three levels of subagents and stalls without this. A plugin cannot set it:

```json
{ "env": { "CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH": "3" } }
```

**Local config**, optional, in `~/.claude/lite-workflow.local.md`: the models per role, the default feature folder and where retro notes go. Copy [`lite-workflow.local.example.md`](lite-workflow.local.example.md) there and keep only the lines you change. Without the file, the defaults in the skill apply.

## How the build runs

```
session (master)
└── lead                    Opus, medium
    ├── group lead          Sonnet, medium; one per task group, each in its own worktree
    │   └── implementer     Sonnet, medium; one per task, one at a time
    └── evaluator           Opus, medium; one pass on the running software
```

The workflow reads each repository's checks from its `AGENTS.md`, `CLAUDE.md` and `README.md`, and never invents one.

## The guard hook

While the plugin is enabled, `hooks/lite-guard.py` runs on every Bash and Agent call in every session, not only during a build. It refuses:

- `git commit -n`, `--no-verify` and `core.hooksPath`;
- a full test suite in the foreground;
- a third full suite of the same family (backend or frontend) from one session's subagents;
- a fork spawned by a subagent.

It matches command text, so a shell command that only mentions one of the git options can be refused too.

## Layout

```
.claude-plugin/                    plugin and marketplace manifests
hooks/                             the guard and its wiring
skills/lite-workflow/              SKILL.md, roles/ (one file per subagent role), scripts/retro.py
skills/interview-deck/             the page that puts decisions to the owner
lite-workflow.local.example.md     template for the per-computer config
CHANGELOG.md                       what each version changed, and why
```
