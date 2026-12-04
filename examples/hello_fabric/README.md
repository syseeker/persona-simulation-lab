# Hello NeMo Fabric

The smallest NeMo Fabric agent: **one config describes the agent, one call runs it, and the agent framework is picked by name.** The same config runs on Deep Agents and on Hermes.

## Files

| File | What it is |
|---|---|
| [`hello_fabric.py`](hello_fabric.py) | The whole example: `FRAMEWORKS`, `build_config()` (the agent) and `main()` (check, then run) |
| [`../../tests/test_hello_fabric.py`](../../tests/test_hello_fabric.py) | Offline unit test: no API key, no model call |

Fabric and its Deep Agents adapter are packages (`nemo-fabric[deepagents]==0.6.1` in the repo's `pyproject.toml`), installed by `uv sync --locked`.

## How it works

1. **Config.** `build_config(framework)` creates a `FabricConfig`: framework (`harness`), model, instructions, tools, workspace and limits.
2. **Check.** `fabric.plan(config)` validates the config and picks the framework adapter. Nothing runs.
3. **Run.** `fabric.run(config, input=...)` starts the framework, which calls the model, and returns a `RunResult` (`status`, `output`).

The only per-framework part is the `FRAMEWORKS` table at the top of `hello_fabric.py`:

```python
FRAMEWORKS = {
    "deepagents": ("nvidia.fabric.langchain.deepagents", {"reasoning_effort": "none"}),
    "hermes": ("nvidia.fabric.hermes", {}),
}
```

Model, instructions, tools and limits are shared. Each framework keeps its own `harness.settings`. For example, Deep Agents needs `reasoning_effort: none`, or this model spends all its tokens thinking and returns an empty answer.

## Run it

```bash
uv sync --locked
uv run pytest tests/test_hello_fabric.py -v -rs                   # offline unit test
uv run python examples/hello_fabric/hello_fabric.py deepagents plan   # offline: check the config
uv run python examples/hello_fabric/hello_fabric.py deepagents        # live: needs NVIDIA_API_KEY in .env
```

The unit test shows four Fabric features: it accepts the config and selects Deep Agents; switching framework keeps model, prompt, tools and limits; it rejects a framework that is not installed; and it rejects a setting Deep Agents cannot do (`append` instructions). All of this happens before anything runs.

## Run the same agent on Hermes

Hermes Agent needs Python 3.14, so it is installed in its own environment ([Hermes adapter guide](https://docs.nvidia.com/nemo/fabric/integrations/harness-integrations/hermes-agent)). This repo's `dev` branch has a script that does it: `python integrations/hermes/bootstrap.py` (from a `dev` checkout). Then:

```bash
export HERMES_PYTHON=/path/to/dev-checkout/integrations/hermes/.venv/bin/python
uv run pytest tests/test_hello_fabric.py -v                       # the Hermes check now runs too
uv run python examples/hello_fabric/hello_fabric.py hermes            # live on Hermes
```

`HERMES_PYTHON` tells Fabric where the Hermes adapter is installed (`discovery`) and which Python launches it (`ADAPTER_PYTHON`).

## Limits of this example

It has no tools, so answers come from the model's own knowledge and can be wrong or invented. The full app grounds answers with its course catalogue. [`src/learning_lab/fabric_target.py`](../../src/learning_lab/fabric_target.py) is this example, grown: it adds the app's prompt, catalogue tools (`config.add_mcp_server`) and a budget gateway. Try it offline: `uv run learning-lab chat "Find a photography class" --engine fabric`.

## References

- [NeMo Fabric docs](https://docs.nvidia.com/nemo/fabric/) and [quickstart notebook](https://github.com/NVIDIA/NeMo-Fabric/blob/main/examples/notebooks/01_quickstart.ipynb) (the pattern used here)
- [Deep Agents adapter](https://docs.nvidia.com/nemo/fabric/integrations/harness-integrations/lang-chain-deep-agents) and [Hermes adapter](https://docs.nvidia.com/nemo/fabric/integrations/harness-integrations/hermes-agent)
