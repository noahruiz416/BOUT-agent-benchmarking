"""Runs Claude Code on a task and reports its tokens and cost. Use it as a pattern for other agents.

    agent-bench run --quick --max-cost 5 --name claude-code --agent "python $PWD/examples/claude_code.py"

It costs money. Options after the file name go to Claude Code, such as `--model haiku`. The agent can run any command,
so use a container.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

done = subprocess.run(["claude", "--print", "--output-format", "json", "--allowedTools", "Bash,Edit,Read,Write", *sys.argv[1:]],
                      input=Path("TASK.md").read_text(), capture_output=True, text=True)
print(done.stdout, done.stderr)
try:
    result = json.loads(done.stdout)
except ValueError:
    sys.exit(done.returncode or 1)
if result.get("is_error") and result.get("api_error_status"):      # a rate limit or an outage is an error, not a failure of the agent
    Path("answer.json").unlink(missing_ok=True)
    sys.exit(127)
usage = result.get("usage", {})
read = [usage.get(k) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")]
Path(os.environ["BENCH_USAGE"]).write_text(json.dumps({
    "tokens_in": None if None in read else sum(read), "tokens_out": usage.get("output_tokens"),
    "cost": result.get("total_cost_usd")}))
sys.exit(done.returncode)
