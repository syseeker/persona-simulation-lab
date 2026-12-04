"""Hello NeMo Fabric: the smallest agent you can run with Fabric.

One config describes the agent. One call runs it.

    uv run python examples/hello_fabric/hello_fabric.py plan   # offline: check the config only
    uv run python examples/hello_fabric/hello_fabric.py        # live: needs NVIDIA_API_KEY in .env
"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from nemo_fabric import (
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

# Which agent framework runs the agent. Change this one value to switch framework.
ADAPTER_ID = "nvidia.fabric.langchain.deepagents"


def build_config(adapter_id: str = ADAPTER_ID) -> FabricConfig:
    """THE CONFIG: everything Fabric needs to know about the agent."""
    return FabricConfig(
        metadata=MetadataConfig(name="hello-fabric"),
        # 1. Framework
        harness=HarnessConfig(adapter_id=adapter_id, resolution="preinstalled", settings={}),
        # 2. Model
        models={
            "default": ModelConfig(
                provider="openai-compatible",
                model="nvidia/nemotron-3.5-lightning-30b-a3b",
                base_url="https://integrate.api.nvidia.com/v1",
                api_key_env="NVIDIA_API_KEY",
                max_tokens=512,
            )
        },
        # 3. Instructions
        instructions=InstructionsConfig(
            system=InstructionConfig(
                content="You are a friendly Singapore course advisor. Answer in three sentences.",
                mode="replace",
            )
        ),
        # 4. Tools (none here; this repo's app adds its course tools via config.add_mcp_server)
        tools=ToolsConfig(enabled=[]),
        # Where it runs and its limits
        environment=EnvironmentConfig(
            provider="local",
            workspace=str(REPO / "runs/hello-fabric/workspace"),
            env_names=["NVIDIA_API_KEY"],
        ),
        runtime=RuntimeConfig(input_schema="chat", output_schema="message", max_turns=10),
    )


async def main() -> None:
    fabric = Fabric()
    config = build_config()

    # THE CHECK: Fabric validates the config and picks the adapter. Nothing runs yet.
    plan = fabric.plan(config, base_dir=REPO)
    print("Config OK. Framework:", plan.adapter.adapter_id)
    if sys.argv[1:] == ["plan"]:
        return

    # THE TRIGGER: Fabric starts the framework, which calls the model, and returns a RunResult.
    load_dotenv(REPO / ".env")
    os.environ.setdefault("ADAPTER_PYTHON", sys.executable)  # Fabric 0.6.1 launches the adapter with this
    Path(config.environment.workspace).mkdir(parents=True, exist_ok=True)  # must exist before the run
    result = await fabric.run(config, base_dir=REPO, input="Find me a beginner photography class.")
    print("Status:", result.status)
    print("Answer:", result.output.to_dict().get("response") if result.output else result.error)


if __name__ == "__main__":
    asyncio.run(main())
