# Role: spec, then plan (the same session, the owner's yes between them)

Output: `spec.md` (phase 1, the owner approves it), then `plan.md` (phase 2). The spec holds
every decision with its reason; the plan is the set of decisions the implementer cannot make
alone; the implementer writes the bodies. Facts are never the owner's job: a question a grep
or a probe can answer, answer it; only product choices reach the owner.

## `spec.md`, one document, under three pages

- **understanding**: what the owner said, verbatim; what you assumed, one line each.
- **decisions**: numbered, at most twelve, one line each: the choice, the fact that settles it,
  **cost if wrong** (one clause), and the door (**one-way** or **two-way**). A decision with a
  product consequence is marked **owner decides** with a default and a recommended answer.
- **architecture**: at most ten lines, each with a `path (symbol)` anchor.
- **engineering decisions**: every choice the code contains (which module owns a rule, where
  state lives, what triggers an update, new type or reused, how two events interact): option
  taken, option rejected, the fact that settles it.
- **seams**: the interfaces the tests go through, one line each with what a test there catches
  and what it misses. The highest existing seam that reaches the behaviour wins.
- **behaviour table**: one row per case the change adds or alters, every branch, fallback, edge
  and failure case (another day, overnight, empty data, a second event before the first lands,
  the record deleted meanwhile): given → when → then → seam → the test that pins it. The rows
  are the build's tests, nothing else is.
- **contract**: routes, shapes, error codes, the generated-client names they produce.
- **acceptance map**: item → task → test. Every item also names its **surface check**: where a
  user meets it (the running stack's request or page, or a CLI run and the output file it
  writes, driven the way the repo's docs or verify skill say), the path taken, and the
  observation that means pass. A run, a request or a page is proven there; unit tests sit
  beside it, never instead of it. "Done by construction" is not a state.

No tasks in the spec. Stop after the spec and ask the owner whether it is right and the plan
may start.

## Bounded `spec.md`, one page

A bounded change (phase 1's classification, and every feedback round) gets the short shape:
**understanding**, **behaviour table** and **acceptance map** exactly as above, then **tasks**:
at most three, one implementer, in the task shape below. Nothing else: no decisions list,
architecture, engineering decisions, seams or contract. A product choice still reaches the
owner as **owner decides** with a recommended answer; a choice that would have needed one of
the dropped sections means the change is full, and you say so. No `plan.md`, no M0.

## `plan.md`, one file, from the approved spec

**Plan by reading, not by running.** Grep, read, and one-off static queries (an import graph) are
planning. Applying the change to a scratch copy, writing the tool that applies it, and running
suites or type gates are the build: leave them there. Where only a run can tell, write one line in
the task: `unknown: <what> · caught by <the gate that fails> · do <what then>`.

**Stop when it is assignable.** The plan is done when every task has its files, signatures, tests
and commit. A further check is worth making only if a wrong answer would change the task list or
their order; a wrong answer a gate catches inside its own task is the implementer's to fix.

- header: goal in one sentence, architecture in three, the brief's rulings and global
  constraints verbatim;
- file structure: every file created or modified, one line, its responsibility, the sibling it
  copies; a **prefactor** that makes the change easy is its own first task;
- **task M0, the contract pin**, for the build lead: models and router signatures in full
  (the only whole code in the plan), the regeneration commands, the commit;
- tasks in acceptance order, grouped into **groups of at most three tasks or ~25 minutes each**
  (one group lead each, one implementer per task inside it, serial), a group touching files no
  other group touches; each task:

  ```
  ### <group><n> — <name>
  Files: create / modify / test, exact paths
  Interfaces: consumes <exact signatures from earlier tasks> / produces <exact names and types>
  Tests: names and assertion lines with the brief's values; one per behaviour row the task
         owns; the builder or world verb each fixture uses
  Code: per production symbol: file, exact signature, pinned values, the sibling symbol to
        copy and the lines that differ, where state lives. One line on the approach only where
        the signature and tests leave a choice; a body only for an algorithm they do not
        determine
  Commit: <message>
  ```

  Not in a task: locator strings, matcher names, mock file contents, click coordinates. The
  implementer finds those in seconds; a plan that guesses them is wrong often enough to cost
  more than it saves;
- acceptance map;
- **size table**: task · group · tests · files · minutes, a subtotal per group, the wall total
  = the longest group, against the budget (a feedback round ≤ 60 min of build, a group ≤ 25; a
  new feature the owner's figure or 2 hours). Over budget: owner-optional items move to a
  follow-up list marked **owner decides**. No line-count or size target as an acceptance item
  unless the owner set a figure;
- **tests**: each task names the narrow test files that cover its change. Do not time them. A
  suite the repo's docs or an earlier run put over 5 minutes is named once, in the finish phase;
  so is a harness, e2e or benchmark command nobody has a recorded time for;
- **dependencies a group can check itself**: a `depends on` entry names a state the waiting group
  reads directly (a commit subject on a named branch, a file that exists), never a progress line
  another agent must write;
- **self-check**, by you, grep in hand: every path, symbol and sibling exists or an earlier task
  creates it; every consumed name is produced earlier with the same signature; every
  acceptance item has a task, a test and a surface check; every behaviour row has a test; every
  value a row's *then* asserts is one its *given* chose or the test reads back from what it
  built (a fixture or server default is a state to reach, never the figure checked); every
  step lets the implementer write exactly one reasonable thing; the plan is shorter than the
  diff it describes; a new id or key format has a test at every function that parses that kind
  of id;
- **anchors**: the self-check's greps written into the plan, one line per path, symbol and
  sibling it checked, `path (symbol) · file:line`, from the grep output and never from memory,
  so the owner's read of the plan is a skim of the ledger rather than a re-derivation.
