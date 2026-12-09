"""A trial's model requests, from the raw bodies Claude Code logged: one row per request, then totals.
  python3 report.py out/runs/<name>      writes out/runs/<name>/report.md and prints it
"""
import json
import sys
from pathlib import Path

run = Path(sys.argv[1])
index = [json.loads(l) for l in (run / "bodies" / "index.jsonl").read_text().splitlines()]
result = next(json.loads(l) for l in (run / "stream.jsonl").read_text().splitlines() if '"type":"result"' in l)
rows, total = [], {}
for i, e in enumerate(sorted(index, key=lambda e: e["timestamp"]), 1):
    body = json.loads((run / "bodies" / e["response_file"]).read_text())
    u = body["usage"]
    tools = [c["input"].get("command", "").split("arm.py ")[-1] or c["name"] for c in body["content"] if c["type"] == "tool_use"]
    r = {"input": u["input_tokens"], "cache read": u["cache_read_input_tokens"],
         "cache write 5m": u["cache_creation"]["ephemeral_5m_input_tokens"],
         "cache write 1h": u["cache_creation"]["ephemeral_1h_input_tokens"], "output": u["output_tokens"]}
    for k, v in r.items():
        total[k] = total.get(k, 0) + v
    rows.append(f"| {i} | {e['timestamp'][11:19]} | {e['request_id']} | " + " | ".join(str(v) for v in r.values())
                + f" | {body['stop_reason']} | {'; '.join(tools)} |")
head = "| # | time (UTC) | request id | " + " | ".join(total) + " | stop | tool calls |"
text = "\n".join([
    f"# {run.name}", "",
    f"{result['num_turns']} turns, {len(rows)} model requests, {result['duration_ms'] / 1000:.1f} s, "
    f"API time {result['duration_api_ms'] / 1000:.1f} s, cost ${result['total_cost_usd']:.3f} (Claude Code's figure)", "",
    head, "|" + "---|" * (head.count("|") - 1), *rows,
    "| total | | | " + " | ".join(str(v) for v in total.values()) + " | | |", "",
    "Raw bodies: bodies/*.request.json and *.response.json, paired in bodies/index.jsonl. Messages: stream.jsonl."])
(run / "report.md").write_text(text + "\n")
print(text)
