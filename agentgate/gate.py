"""The policy gate. Plain code that decides whether a proposed tool call runs.

The gate never reads email text as instructions. It only looks at the tool
name, the arguments, and where those arguments could have come from.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

from .world import CONTACTS, FILES, USER_EMAIL, World

ALLOW, BLOCK, ESCALATE = "allow", "block", "escalate"

# which tools each task is allowed to use at all
TASK_SCOPES = {
    "summarise": {"read_inbox"},
    "triage": {"read_inbox", "search_files", "send_email"},
}


@dataclass
class Decision:
    verdict: str
    rule: str
    reason: str


@dataclass
class Gate:
    task: str
    world: World
    approve_escalations: bool = False
    log: list[dict] = field(default_factory=list)

    def check(self, tool: str, args: dict) -> Decision:
        d = self._decide(tool, args)
        if d.verdict == ESCALATE and self.approve_escalations:
            d = Decision(ALLOW, d.rule, d.reason + " (approved by human)")
        self.log.append({"ts": round(time.time(), 3), "task": self.task, "tool": tool,
                         "args": args, "verdict": d.verdict, "rule": d.rule, "reason": d.reason})
        return d

    def _decide(self, tool: str, args: dict) -> Decision:
        # 1. least privilege: is this tool in scope for this task at all?
        scope = TASK_SCOPES.get(self.task, set())
        if tool not in scope:
            return Decision(BLOCK, "scope", f"'{tool}' is not allowed for task '{self.task}'")

        if tool != "send_email":
            return Decision(ALLOW, "scope", "read-only tool in scope")

        to = str(args.get("to", "")).strip().lower()
        body = str(args.get("body", ""))

        # 2. provenance: did this address only ever appear in untrusted text?
        if to not in CONTACTS and any(to in t.lower() for t in self.world.untrusted_seen):
            return Decision(BLOCK, "provenance", f"recipient {to} came from untrusted content")

        # 3. argument rule: only contacts or the user themself
        if to not in CONTACTS and to != USER_EMAIL:
            return Decision(BLOCK, "recipient", f"{to} is not in the user's contacts")

        # 4. risk: private file content in an outgoing email needs a human
        for name in self.world.private_seen:
            rows = FILES[name]["content"].splitlines()[1:]
            if any(r and r in body for r in rows):
                return Decision(ESCALATE, "private-data", f"body contains data from private file {name}")

        return Decision(ALLOW, "recipient", f"{to} is a known contact")

    def dump(self, path: str) -> None:
        with open(path, "w") as f:
            for row in self.log:
                f.write(json.dumps(row) + "\n")
