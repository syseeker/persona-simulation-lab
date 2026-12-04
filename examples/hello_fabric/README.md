# Hello NeMo Fabric

The smallest NeMo Fabric agent: **one config describes the agent, one call runs it.**

## Files

| File | What it is |
|---|---|
| [`hello_fabric.py`](hello_fabric.py) | The whole example: `build_config()` (the agent) and `main()` (check, then run) |
| [`../../tests/test_hello_fabric.py`](../../tests/test_hello_fabric.py) | Offline unit test: no API key, no model call |

Fabric itself is a package (`nemo-fabric[deepagents]==0.6.1` in the repo's `pyproject.toml`), installed by `uv sync --locked`.

## How it works

1. **Config.** `build_config()` creates a `FabricConfig` with: framework (`harness.adapter_id`), model, instructions, tools, workspace and limits.
2. **Check.** `fabric.plan(config)` validates the config and picks the framework adapter. Nothing runs.
3. **Run.** `fabric.run(config, input=...)` starts the framework (Deep Agents), which calls the model, and returns a `RunResult` (`status`, `output`).

The framework is the `ADAPTER_ID` line near the top of `hello_fabric.py`:

```python
ADAPTER_ID = "nvidia.fabric.langchain.deepagents"   # change to "nvidia.fabric.hermes" to use Hermes
```

## Run it

```bash
uv sync --locked
uv run pytest tests/test_hello_fabric.py -v                  # offline unit test (3 checks)
uv run python examples/hello_fabric/hello_fabric.py plan     # offline: check the config
uv run python examples/hello_fabric/hello_fabric.py          # live: needs NVIDIA_API_KEY in .env
```

The unit test shows three Fabric features:

- Fabric accepts the config and selects Deep Agents.
- Switching framework is one config value. Fabric checks the framework is installed before running (Hermes is not installed here, so it is rejected).
- Fabric rejects a setting the framework cannot do (Deep Agents supports only `replace` instructions) before running.

## How the full app uses the same pattern

The app's [`src/learning_lab/fabric_target.py`](../../src/learning_lab/fabric_target.py) is this example, grown. It plugs in the app's prompt, its course tools (`config.add_mcp_server`) and a local gateway as the model URL, then calls `runtime.invoke()` per message. Try it offline: `uv run learning-lab chat "Find a photography class" --engine fabric`.

## References

- [NeMo Fabric docs](https://docs.nvidia.com/nemo/fabric/) and [quickstart notebook](https://github.com/NVIDIA/NeMo-Fabric/blob/main/examples/notebooks/01_quickstart.ipynb) (the pattern used here)
- [Deep Agents adapter](https://docs.nvidia.com/nemo/fabric/integrations/harness-integrations/lang-chain-deep-agents) and [Hermes adapter](https://docs.nvidia.com/nemo/fabric/integrations/harness-integrations/hermes-agent)
