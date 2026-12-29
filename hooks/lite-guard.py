#!/usr/bin/env python3
"""PreToolUse guard for the lite workflow (Bash and Agent calls, every session).

Four rules of the lite-workflow skill, refused
deterministically (exit 2, reason on stderr):

  1. `git commit -n` / `--no-verify` / `core.hooksPath` — hooks stay on for every commit.
  2. A full test suite in the foreground — run it with run_in_background and narrow it to files.
  3. A third full suite from a session's subagents — baseline and after-build are the two.
  4. A fork spawned by a subagent — subagents are fresh general-purpose agents.

The main session is never counted for rule 3 and never blocked for rule 4; only calls carrying
an agent_id (made inside a subagent) are. Anything the script cannot parse is allowed: a guard
that crashes must fail open.
"""
import json
import os
import re
import shlex
import sys

SUITE_RUNNERS = re.compile(r"(^|/)(pytest|vitest|jest)$")
MAKE_SUITES = {"unit-test", "test", "frontend-unit-test", "frontend-test-docker", "test-docker", "test-ui-docker"}
JS_MARKERS = ("vitest", "jest", "npm", "npx", "frontend")
NARROW_FLAGS = {"-k", "-t", "--testNamePattern", "--grep", "-g", "--co", "--collect-only", "--version", "-h", "--help"}
NARROW_SUFFIX = (".py", ".ts", ".tsx", ".js", ".jsx", ".mjs")


def deny(reason):
    sys.stderr.write("lite-guard: " + reason + "\n")
    sys.exit(2)


def segments(command):
    """Split a shell command on && || ; | into token lists; rtk prefixes stripped."""
    try:
        tokens = shlex.split(command)
    except ValueError:
        tokens = command.split()
    out, cur = [], []
    for tok in tokens:
        if tok in ("&&", "||", ";", "|"):
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append(tok)
    if cur:
        out.append(cur)
    cleaned = []
    for seg in out:
        while seg and seg[0] in ("rtk", "proxy", "sudo", "env", "time", "nohup"):
            seg = seg[1:]
        cleaned.append(seg)
    return cleaned


def check_commit(seg):
    if "git" not in seg:
        return
    joined = " ".join(seg)
    if "core.hooksPath" in joined:
        deny("git core.hooksPath is off limits: hooks stay on for every commit.")
    if "commit" not in seg:
        return
    after = seg[seg.index("commit") + 1:]
    for tok in after:
        if tok == "--no-verify" or (tok.startswith("-") and not tok.startswith("--") and "n" in tok[1:]):
            deny("`git commit -n` / `--no-verify` is off limits: hooks stay on for every commit; "
                 "a hook that rewrites files: add them, commit again.")


def is_suite(seg):
    """True when the segment runs a test runner on more than named files."""
    if not seg:
        return False
    runner = any(SUITE_RUNNERS.search(t) for t in seg)
    if not runner and "npm" in seg:
        i = seg.index("npm")
        rest = seg[i + 1:]
        runner = bool(rest) and (rest[0] == "test" or (rest[0] == "run" and len(rest) > 1 and rest[1].startswith("test")))
    if not runner and "make" in seg:
        i = seg.index("make")
        runner = any(t in MAKE_SUITES for t in seg[i + 1:])
    if not runner:
        return False
    for tok in seg:
        if tok in NARROW_FLAGS or "::" in tok:
            return False
        if tok.endswith(NARROW_SUFFIX) and not tok.startswith("-"):
            return False
        if re.match(r"^(\./)?(test|tests|src|frontend/test|frontend/src)(/|$)", tok):
            return False
    return True


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    tool = data.get("tool_name")
    tool_input = data.get("tool_input") or {}
    in_subagent = bool(data.get("agent_id"))

    if tool == "Agent":
        if in_subagent and tool_input.get("subagent_type") == "fork":
            deny("a fork inherits the dispatcher's context; subagents are fresh general-purpose agents "
                 "briefed with a role file and its placeholders.")
        return

    if tool != "Bash":
        return
    command = tool_input.get("command") or ""
    background = bool(tool_input.get("run_in_background"))
    for seg in segments(command):
        check_commit(seg)
        if not is_suite(seg):
            continue
        if not background:
            deny("a full test suite in the foreground. Run it with run_in_background: true and the "
                 "output to a file, or narrow it to the test files you touched.")
        if in_subagent:
            family = "js" if any(m in t for t in seg for m in JS_MARKERS) else "py"
            state_dir = data.get("scratchpad_dir") or os.path.join("/tmp", "lite-guard")
            try:
                os.makedirs(state_dir, exist_ok=True)
                path = os.path.join(state_dir, "lite-guard-suites-%s-%s" % (family, data.get("session_id", "s")))
                count = int(open(path).read().strip() or 0) if os.path.exists(path) else 0
                if count >= 2:
                    deny("the full %s suite has already run twice in this session's subagents (baseline, "
                         "after the build). Re-run the failing suite files only." % family)
                with open(path, "w") as fh:
                    fh.write(str(count + 1))
            except SystemExit:
                raise
            except Exception:
                pass


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        pass
