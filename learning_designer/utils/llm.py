"""Shared LLM helper used by all agent nodes."""

from __future__ import annotations

import os

from langchain_anthropic import ChatAnthropic


def get_llm(temperature: float = 0.4) -> ChatAnthropic:
    """Return a configured ChatAnthropic instance.

    Uses ANTHROPIC_API_KEY from the environment. The model defaults to
    claude-sonnet-4-20250514 but can be overridden via LEARNING_DESIGNER_MODEL.
    """
    return ChatAnthropic(
        model=os.getenv("LEARNING_DESIGNER_MODEL", "claude-sonnet-4-20250514"),
        temperature=temperature,
        max_tokens=4096,
    )
