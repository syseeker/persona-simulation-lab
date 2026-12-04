"""Offline checks for examples/hello_fabric. Fabric.plan() validates a config without running it,
so no model is called and no API key is needed."""

import importlib.util

import pytest
from nemo_fabric import Fabric, FabricConfigError

from learning_lab.settings import ROOT

spec = importlib.util.spec_from_file_location("hello_fabric", ROOT / "examples/hello_fabric/hello_fabric.py")
hello = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hello)


def test_fabric_accepts_the_config_and_picks_deep_agents():
    plan = Fabric().plan(hello.build_config(), base_dir=ROOT)
    assert plan.adapter.adapter_id == "nvidia.fabric.langchain.deepagents"


def test_switching_framework_is_one_config_value():
    deepagents = hello.build_config()
    hermes = hello.build_config(adapter_id="nvidia.fabric.hermes")
    assert hermes.harness.adapter_id == "nvidia.fabric.hermes"
    assert hermes.models == deepagents.models
    assert hermes.instructions == deepagents.instructions
    # Fabric checks the framework is installed before anything runs. Hermes is not installed here.
    with pytest.raises(FabricConfigError, match="unknown adapter `nvidia.fabric.hermes`"):
        Fabric().plan(hermes, base_dir=ROOT)


def test_fabric_rejects_a_setting_the_framework_cannot_do():
    config = hello.build_config()
    config.instructions.system.mode = "append"  # Deep Agents only supports "replace"
    with pytest.raises(FabricConfigError, match="mode `append` is not supported"):
        Fabric().plan(config, base_dir=ROOT)
