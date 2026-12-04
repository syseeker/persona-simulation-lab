"""Hello NeMo Fabric: the smallest agent you can run with Fabric, on more than one framework.

One config describes the agent. One call runs it. The framework is chosen by name.

    uv run python examples/hello_fabric/hello_fabric.py deepagents plan   # offline: check the config only
    uv run python examples/hello_fabric/hello_fabric.py deepagents        # live: needs NVIDIA_API_KEY
    uv run python examples/hello_fabric/hello_fabric.py hermes            # live: also needs HERMES_PYTHON
"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from nemo_fabric import (
    DiscoveryConfig,
    EnvironmentConfig,
    Fabric,
    FabricConfig,
    HarnessConfig,
    InstructionConfig,
    InstructionsConfig,
    MetadataConfig,
    ModelConfig,
    RuntimeConfig,
    ToolsConfig,
)

REPO = Path(__file__).resolve().parents[2]

# The only per-framework part: which adapter runs the agent, plus that framework's own settings.
# Both turn off the model's long hidden "thinking"; without it Deep Agents spends all tokens thinking.
FRAMEWORKS = {
    "deepagents": ("nvidia.fabric.langchain.deepagents", {"reasoning_effort": "none"}),
    "hermes": ("nvidia.fabric.hermes", {}),
}

# Hermes needs Python 3.14, so it lives in its own environment. Point this at that environment's python.
HERMES_PYTHON = os.getenv("HERMES_PYTHON")


def build_config(framework: str = "deepagents") -> FabricConfig:
    """THE CONFIG: everything Fabric needs to know about the agent."""
    adapter_id, settings = FRAMEWORKS[framework]
    discovery = DiscoveryConfig()
    if framework == "hermes" and HERMES_PYTHON:
        # Tell Fabric where the separately installed Hermes adapter is.
        discovery = DiscoveryConfig(
            local_paths=[str(Path(HERMES_PYTHON).parents[1] / "share/nemo-fabric/adapters/hermes")]
        )
    return FabricConfig(
        metadata=MetadataConfig(name="hello-fabric"),
        discovery=discovery,
        # 1. Framework
        harness=HarnessConfig(adapter_id=adapter_id, resolution="preinstalled", settings=settings),
        # 2. Model (shared by every framework)
        models={
            "default": ModelConfig(
                provider="openai-compatible",
                model="nvidia/nemotron-3.5-lightning-30b-a3b",
                base_url="https://integrate.api.nvidia.com/v1",
                api_key_env="NVIDIA_API_KEY",
                max_tokens=512,
            )
        },
        # 3. Instructions (shared)
        instructions=InstructionsConfig(
            system=InstructionConfig(
                content="You are a friendly Singapore course advisor. Answer in three sentences.",
                mode="replace",
            )
        ),
        # 4. Tools (none here; this repo's app adds its course tools via config.add_mcp_server)
        tools=ToolsConfig(enabled=[]),
        # Where it runs and its limits (shared)
        environment=EnvironmentConfig(
            provider="local",
            workspace=str(REPO / "runs/hello-fabric" / framework),
            env_names=["NVIDIA_API_KEY"],
        ),
        runtime=RuntimeConfig(input_schema="chat", output_schema="message", max_turns=10),
    )


async def main(framework: str, plan_only: bool) -> None:
    fabric = Fabric()
    config = build_config(framework)

    # THE CHECK: Fabric validates the config and picks the adapter. Nothing runs yet.
    plan = fabric.plan(config, base_dir=REPO)
    print(f"Config OK. Framework: {plan.adapter.adapter_id}")
    if plan_only:
        return

    # THE TRIGGER: Fabric starts the framework, which calls the model, and returns a RunResult.
    load_dotenv(REPO / ".env")
    if not os.getenv("NVIDIA_API_KEY") and os.getenv("NGC_API_KEY"):
        os.environ["NVIDIA_API_KEY"] = os.environ["NGC_API_KEY"]  # an NGC key also works for this API
    # Fabric 0.6.1 launches the adapter with this Python.
    os.environ["ADAPTER_PYTHON"] = HERMES_PYTHON if framework == "hermes" else sys.executable
    Path(config.environment.workspace).mkdir(parents=True, exist_ok=True)  # must exist before the run
    result = await fabric.run(config, base_dir=REPO, input="Find me a beginner photography class.")
    print("Status:", result.status)
    print("Answer:", result.output.to_dict().get("response") if result.output else result.error)


if __name__ == "__main__":
    args = sys.argv[1:]
    name = args[0] if args and args[0] in FRAMEWORKS else "deepagents"
    if name == "hermes" and not HERMES_PYTHON:
        sys.exit("Set HERMES_PYTHON to the python of your Hermes environment (see README).")
    asyncio.run(main(name, plan_only="plan" in args))
