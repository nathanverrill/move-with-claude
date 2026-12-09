#!/bin/sh
# One trial: reset the task, give Claude Code only its objective, then evaluate. Everything is kept in
# out/runs/<name>/: every raw model request and response body as Claude Code sent and received it
# (OTEL_LOG_RAW_API_BODIES; usage and caching are in each response), the message stream, the start and end
# of the world, the evaluation, and report.md (one row per request: tokens, cache reads and writes).
#   ./trial.sh tasks/<task>.json <seed> <name>
set -e
cd "$(dirname "$0")"
task=$1 seed=$2 out=out/runs/$3
mkdir -p "$out/bodies"
A='docker compose run --rm -q tabletop python arm.py'
$A reset "$task" --seed "$seed" > "$out/start.json"
objective=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['objective'])" "$task")
start=$(date +%s)
CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_LOGS_EXPORTER=none OTEL_METRICS_EXPORTER=none \
OTEL_LOG_RAW_API_BODIES="file:$PWD/$out/bodies" \
claude -p "$objective" --setting-sources project --permission-mode dontAsk --effort low \
  --output-format stream-json --verbose \
  --allowedTools "Bash($A observe:*)" "Bash($A move:*)" "Bash($A grasp)" "Bash($A release)" "Bash($A evaluate)" "Read" \
  < /dev/null > "$out/stream.jsonl" 2> "$out/claude.err" || true
echo "{\"task\": \"$task\", \"seed\": $seed, \"wall_s\": $(( $(date +%s) - start ))}" > "$out/trial.json"
$A evaluate > "$out/evaluate.json"
$A observe --image > "$out/end.json" && cp out/view.png "$out/end.png"
python3 report.py "$out" > /dev/null
cat "$out/evaluate.json"
