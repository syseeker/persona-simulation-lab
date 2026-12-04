"""Offline checks for examples/hello_fabric. Fabric.plan() validates a config without running it,
so no model is called and no API key is needed."""

import importlib.util
from pathlib import Path

import pytest
from nemo_fabric import Fabric, FabricConfigError

from learning_lab.settings import ROOT

spec = importlib.util.spec_from_file_location("hello_fabric", ROOT / "examples/hello_fabric/hello_fabric.py")
hello = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hello)


def test_fabric_accepts_the_config_and_picks_deep_agents():
    plan = Fabric().plan(hello.build_config("deepagents"), base_dir=ROOT)
    assert plan.adapter.adapter_id == "nvidia.fabric.langchain.deepagents"


def test_switching_framework_keeps_model_prompt_tools_and_limits():
    deepagents = hello.build_config("deepagents")
    hermes = hello.build_config("hermes")
    assert hermes.harness.adapter_id == "nvidia.fabric.hermes"
    # Shared by both frameworks:
    assert hermes.models == deepagents.models
    assert hermes.instructions == deepagents.instructions
    assert hermes.tools == deepagents.tools
    assert hermes.runtime == deepagents.runtime


def test_fabric_rejects_a_framework_that_is_not_installed(monkeypatch):
    monkeypatch.setattr(hello, "HERMES_PYTHON", None)  # Hermes is not in this environment
    with pytest.raises(FabricConfigError, match="unknown adapter `nvidia.fabric.hermes`"):
        Fabric().plan(hello.build_config("hermes"), base_dir=ROOT)


def test_fabric_rejects_a_setting_the_framework_cannot_do():
    config = hello.build_config("deepagents")
    config.instructions.system.mode = "append"  # Deep Agents only supports "replace"
    with pytest.raises(FabricConfigError, match="mode `append` is not supported"):
        Fabric().plan(config, base_dir=ROOT)


def test_fabric_accepts_the_same_config_on_hermes():
    if not (hello.HERMES_PYTHON and Path(hello.HERMES_PYTHON).exists()):
        pytest.skip("Hermes not installed: set HERMES_PYTHON to its Python 3.14 environment (see README)")
    plan = Fabric().plan(hello.build_config("hermes"), base_dir=ROOT)
    assert plan.adapter.adapter_id == "nvidia.fabric.hermes"
