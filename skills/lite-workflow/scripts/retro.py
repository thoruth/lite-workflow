#!/usr/bin/env python3
"""Minutes per subagent by tool kind, from a Claude Code session transcript.

Usage: retro.py <session.jsonl>   (reads <session dir>/subagents/agent-*.jsonl beside it)
Each gap between two tool calls is charged to the call that preceded it.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

KINDS = [
    ("mutation", r"mutat|\.bak|git checkout -- |git stash"),
    ("test", r"vitest|pytest|npm test|npm run test"),
    ("lint/type", r"lint|tsc|eslint|pyright|typecheck|prettier|ruff"),
    ("guideline", r"guideline"),
    ("git", r"^git |&& git "),
    ("read", r"^(cat|grep|rg|sed -n|head|tail|ls|find|wc|git show|git diff)\b"),
    ("edit", r"sed -i|python3 - <<|cat > |perl -"),
]


def kind_of(name, inp):
    if name == "Bash":
        cmd = inp.get("command", "").strip()
        for k, rx in KINDS:
            if re.search(rx, cmd):
                return k
        return "bash-other"
    if name in ("Read", "Grep", "Glob"):
        return "read"
    if name in ("Edit", "Write", "MultiEdit"):
        return "edit"
    return name


def main(path):
    sub = os.path.join(path[:-6], "subagents")
    files = sorted(glob.glob(os.path.join(sub, "agent-*.jsonl")))
    if not files:
        sys.exit(f"no subagent transcripts under {sub}")
    for f in files:
        meta = f[:-6] + ".meta.json"
        m = json.load(open(meta)) if os.path.exists(meta) else {}
        desc = m.get("description", "?")
        who = f"depth {m.get('spawnDepth', '?')}"
        if m.get("parentAgentId"):
            who += f", under {m['parentAgentId'][:6]}"
        if m.get("model"):
            who += f", {m['model']}"
        ev = []
        for line in open(f):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            t = d.get("timestamp")
            if not t or d.get("type") != "assistant":
                continue
            ts = datetime.datetime.fromisoformat(t.replace("Z", "+00:00"))
            for c in d.get("message", {}).get("content", []) or []:
                if isinstance(c, dict) and c.get("type") == "tool_use":
                    inp = c.get("input", {})
                    label = inp.get("command", inp.get("file_path", ""))
                    ev.append((ts, kind_of(c["name"], inp), str(label).replace("\n", " ")[:90]))
        if len(ev) < 2:
            continue
        tot, cnt, gaps = collections.Counter(), collections.Counter(), []
        for a, b in zip(ev, ev[1:]):
            g = (b[0] - a[0]).total_seconds()
            tot[a[1]] += g
            cnt[a[1]] += 1
            gaps.append((g, a[1], a[2]))
        wall = (ev[-1][0] - ev[0][0]).total_seconds() / 60
        print(f"\n== {desc} ({who})  {wall:.0f} min, {len(ev)} tool calls")
        for k, v in tot.most_common():
            print(f"  {k:11s} {cnt[k]:4d} calls {v / 60:6.1f} min")
        print("  longest gaps:")
        for g, k, l in sorted(gaps, reverse=True)[:10]:
            print(f"    {g / 60:5.1f} min  {k:11s} {l}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".jsonl"):
        sys.exit(__doc__)
    main(sys.argv[1])
