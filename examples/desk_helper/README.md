# Desk Helper

Desk Helper is a small sample product: an AI agent that works on the files in a folder. It shows how to add agent-bench to a real project, with the folder layout from [the main README](../../README.md#running-your-own-agent).

I recommend starting with the [notebook](walkthrough.ipynb). It uses saved results from a real model to find a problem in the agent, and to see if the model is good enough for the product. You can read it on GitHub with its output.

| File | Purpose |
| --- | --- |
| `desk_helper/` | The product: a LangChain agent with tools for files and an optional tool for Python |
| `benchmarks/run_desk_helper.py` | The script that passes a task to the agent |
| `benchmarks/results/` | Saved results of four versions with a small open model |
| `pyproject.toml` | The dependencies of the product. agent-bench is not one of them, because it is a separate command |

## How to Run the Project

You need [uv](https://docs.astral.sh/uv/) and a model. The agent changes files, and with `--python` it also runs code that the model wrote. Because of this, use it in [a container](../../docs/connecting.md#running-in-a-container).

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

The saved results are from version 1 of the tasks. Since the current version is 2, `agent-bench report` can compare them with each other but not with a new run.

## Using a Local Model

A local server with the same interface as OpenAI also works, such as Ollama. This is free, though it is slow without a GPU. On 4 CPU cores, the 9 trials of one version took between 20 and 50 minutes in total.

```bash
ollama pull qwen3:4b
export OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=none DESK_MODEL=openai:qwen3:4b
```
