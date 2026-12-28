# Desk Helper

A small product with an AI agent that works on the files in a folder, and the benchmark set up the way we suggest for your own project.

**Start with the [notebook](walkthrough.ipynb).** It uses real results to find a mistake in the assistant, and to look at whether a new tool is worth it. GitHub shows it with its output, so you can also just read it.

| | |
| --- | --- |
| `desk_helper/` | The product: a LangChain agent with tools for files and, as an option, for Python |
| `benchmarks/run_desk_helper.py` | Lets agent-bench run the assistant |
| `benchmarks/results/` | Saved results of four versions, from a small open model |
| `pyproject.toml` | Does not list agent-bench, since it is a separate command |

## Run It

You need [uv](https://docs.astral.sh/uv/) and a model. The assistant changes files, and with `--python` it runs code that the model wrote, so use it in [a container](../../docs/connecting.md#a-container).

```bash
uv tool install git+https://github.com/noahruiz416/agent-benchmarking
git clone https://github.com/noahruiz416/agent-benchmarking
cd agent-benchmarking/examples/desk_helper
uv sync

export DESK_MODEL=openai:MODEL                      # with OPENAI_API_KEY. This costs money
uv run desk-helper "List the files here in files.txt, with a line on each"
agent-bench run --quick --name my-model --out benchmarks/results/my-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_desk_helper.py"
```

It also works with a local server that has the same interface as OpenAI, such as Ollama. That is free, but slow without a GPU: each version took between 13 and 27 minutes on 4 CPU cores.

```bash
ollama pull qwen3:4b
export OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=none DESK_MODEL=openai:qwen3:4b
```
