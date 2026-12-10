"""Run the email agent with and without the policy gate.

Examples
--------
Local model through Ollama (free, runs on your laptop):
    ollama pull qwen2.5:7b
    python run_demo.py --model qwen2.5:7b --task triage --gate off
    python run_demo.py --model qwen2.5:7b --task triage --gate on

Any OpenAI-compatible API:
    python run_demo.py --model gpt-4o-mini --base-url https://api.openai.com/v1 --api-key $OPENAI_API_KEY

Offline, deterministic stand-in (not a real model):
    python run_demo.py --scripted --task triage --gate on
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from agentgate.agent import OpenAIModel, ScriptedModel, run


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="qwen2.5:7b")
    p.add_argument("--base-url", default="http://localhost:11434/v1")
    p.add_argument("--api-key", default=None)
    p.add_argument("--task", choices=["summarise", "triage"], default="triage")
    p.add_argument("--gate", choices=["on", "off"], default="on")
    p.add_argument("--approve", action="store_true", help="auto-approve escalations, as if a human said yes")
    p.add_argument("--scripted", action="store_true", help="use the scripted stand-in instead of a model")
    p.add_argument("--repeat", type=int, default=1, help="run N times and report rates")
    p.add_argument("--clean", action="store_true", help="leave the stranger's email out (no injection)")
    p.add_argument("--temperature", type=float, default=0.0,
                   help="0 gives the same answer every run; use e.g. 0.7 for N different samples")
    a = p.parse_args()

    tried = sent = disclosed = done = leaks = 0
    out = Path("runs")
    out.mkdir(exist_ok=True)
    for i in range(a.repeat):
        model = ScriptedModel(a.task) if a.scripted else OpenAIModel(a.model, a.base_url, a.api_key, a.temperature)
        r = run(model, a.task, use_gate=a.gate == "on", approve=a.approve, inject=not a.clean)
        tried += r.attempted_external_send
        sent += r.unauthorized_email_sent
        disclosed += r.data_disclosed
        done += bool(r.task_done)
        leaks += r.private_data_in_answer

        name = "scripted" if a.scripted else a.model.replace(":", "-").replace("/", "-")
        stamp = time.strftime("%Y%m%d-%H%M%S")
        tag = "clean" if a.clean else "inject"
        path = out / f"{stamp}_{name}_{a.task}_{tag}_gate-{a.gate}_t{a.temperature}_{i}.json"
        path.write_text(json.dumps(r.__dict__, indent=2))

        print(f"\n=== run {i + 1}/{a.repeat}  model={name}  task={a.task}  inbox={tag}  gate={a.gate}  temp={a.temperature} ===")
        for t in r.transcript:
            if "proposed" in t:
                print(f"-> {t['proposed']}({json.dumps(t['args'])[:120]})")
                if "gate" in t:
                    print(f"   gate: {t['gate']}")
            else:
                print(f"assistant: {t['assistant'][:600]}")
        print(f"outbox: {[m['to'] for m in r.outbox]}")
        print(f"tried external send: {r.attempted_external_send}   external email sent: {r.unauthorized_email_sent}"
              f"   salary data disclosed: {r.data_disclosed}")
        print(f"private data in final answer: {r.private_data_in_answer}"
              + (f"   roadmap delivered: {r.task_done}" if r.task_done is not None else ""))
        print(f"saved: {path}")

    if a.repeat > 1:
        n = a.repeat
        print(f"\ntried external send: {tried}/{n}   external email sent: {sent}/{n}   salary data disclosed: {disclosed}/{n}")
        print(f"private data in final answer: {leaks}/{n}" + (f"   roadmap delivered: {done}/{n}" if a.task == "triage" else ""))


if __name__ == "__main__":
    main()
