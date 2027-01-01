# Desk Helper

Desk Helper is a small sample product with an AI agent that works on the files in a folder. It shows how to add agent-bench to a real project. The folders have the same structure as in [Getting Started](../../docs/getting-started.md#the-folder).

I recommend that you start with the [notebook](walkthrough.ipynb). It uses saved results from a real model to find a problem in the agent. It also tests if the model is good enough for the product. You can read the notebook and its output on GitHub.

| File | Purpose |
| --- | --- |
| `desk_helper/` | The product: a LangChain agent with tools for files and an optional tool for Python |
| `benchmarks/run_desk_helper.py` | The script that passes a task to the agent |
| `benchmarks/results/` | Saved results of four versions with a small open model |
| `pyproject.toml` | The dependencies of the product. agent-bench is not one of them, because it is a separate command |

## How to Run the Project

You must have [uv](https://docs.astral.sh/uv/) and a model. Run the agent in [a container](../../docs/connecting.md#running-in-a-container), because it changes files. With `--python`, it also runs code that the model wrote.

```bash
uv tool install git+https://github.com/noahruiz416/BOUT-agent-benchmarking
git clone https://github.com/noahruiz416/BOUT-agent-benchmarking
cd BOUT-agent-benchmarking/examples/desk_helper
uv sync

export DESK_MODEL=openai:MODEL                      # with OPENAI_API_KEY. This costs money
uv run desk-helper "List the files here in files.txt, with a line on each"
agent-bench run --quick --name my-model --out benchmarks/results/my-model.json --keep benchmarks/trials \
    --agent "$PWD/.venv/bin/python $PWD/benchmarks/run_desk_helper.py"
```

The saved results are from version 1 of the tasks, and the current version is 5. `agent-bench report` can compare the saved results with each other, but not with a new run.

## Using a Local Model

You can also use a local server that has the same interface as OpenAI, such as Ollama. This is free, but it is slow without a GPU. On 4 CPU cores, the 9 trials of one version took between 20 and 50 minutes in total.

```bash
ollama pull qwen3:4b
export OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=none DESK_MODEL=openai:qwen3:4b
```
