"""Tests for MiMo API client."""

import pytest
from mimo_agent.config import MiMoConfig
from mimo_agent.models import Message, Role


def test_config_defaults():
    config = MiMoConfig(api_key="test-key")
    assert config.model == "mimo-v2.5"
    assert config.max_tokens == 4096
    assert config.temperature == 0.7


def test_config_validate_api_key():
    config = MiMoConfig(api_key="")
    with pytest.raises(ValueError, match="MIMO_API_KEY"):
        config.validate_api_key()


def test_message_creation():
    msg = Message(role=Role.USER, content="Hello")
    assert msg.role == Role.USER
    assert msg.content == "Hello"


def test_message_serialization():
    msg = Message(role=Role.USER, content="test")
    data = msg.model_dump(exclude_none=True)
    assert data["role"] == "user"
    assert data["content"] == "test"
