"""Presentation-layer adapter between Streamlit chat state and the agent."""

import json
from dataclasses import dataclass
from typing import Any


KNOWLEDGE_TOOL_NAME = "search_project_knowledge"


def normalize_math_delimiters(text: str) -> str:
    """Convert common display-math delimiters to Streamlit-compatible syntax."""

    return text.replace(r"\[", "\n$$\n").replace(r"\]", "\n$$\n")


@dataclass(frozen=True)
class Citation:
    """One approved document location used during an agent turn."""

    source: str
    section: str


@dataclass(frozen=True)
class ChatTurnResult:
    """UI-safe answer and its structured knowledge citations."""

    content: str
    citations: tuple[Citation, ...]
    provenance: str
    tools_used: tuple[str, ...]


def render_message_content(content: Any) -> str:
    """Convert LangChain response content into text suitable for the UI."""

    if isinstance(content, str):
        return normalize_math_delimiters(content)

    if isinstance(content, list):
        text_blocks = [
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        ]
        if text_blocks:
            return normalize_math_delimiters("\n".join(text_blocks))

    return normalize_math_delimiters(json.dumps(content, default=str))


def _parse_tool_content(content: Any) -> Any:
    """Decode tool content whether LangChain preserved it or serialized it."""

    if not isinstance(content, str):
        return content

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return None


def extract_knowledge_citations(messages: list[Any]) -> tuple[Citation, ...]:
    """Collect unique source locations returned by the knowledge tool."""

    citations: list[Citation] = []
    seen: set[tuple[str, str]] = set()

    for message in messages:
        if (
            getattr(message, "type", None) != "tool"
            or getattr(message, "name", None) != KNOWLEDGE_TOOL_NAME
        ):
            continue

        passages = _parse_tool_content(getattr(message, "content", None))
        if not isinstance(passages, list):
            continue

        for passage in passages:
            if not isinstance(passage, dict):
                continue

            source = passage.get("source")
            section = passage.get("section")
            if not isinstance(source, str) or not isinstance(section, str):
                continue

            key = (source, section)
            if key not in seen:
                seen.add(key)
                citations.append(Citation(source=source, section=section))

    return tuple(citations)


def extract_tool_names(messages: list[Any]) -> tuple[str, ...]:
    """Return unique tools in the order the agent used them."""

    names: list[str] = []
    for message in messages:
        if getattr(message, "type", None) != "tool":
            continue
        name = getattr(message, "name", None)
        if isinstance(name, str) and name and name not in names:
            names.append(name)
    return tuple(names)


def classify_provenance(tool_names: tuple[str, ...]) -> str:
    """Classify an answer from the tools that actually produced its context."""

    used_knowledge = KNOWLEDGE_TOOL_NAME in tool_names
    used_analytics = any(
        tool_name != KNOWLEDGE_TOOL_NAME for tool_name in tool_names
    )

    if used_knowledge and used_analytics:
        return "Documentation + live analytics"
    if used_knowledge:
        return "Project documentation"
    if used_analytics:
        return "Live analytics"
    return "Agent reasoning only"


def run_chat_turn(
    agent: Any,
    messages: list[dict[str, str]],
) -> ChatTurnResult:
    """Invoke the agent and return a display-safe answer with source metadata."""

    result = agent.invoke({"messages": messages})
    result_messages = result["messages"]
    final_message = result_messages[-1]
    tool_names = extract_tool_names(result_messages)
    return ChatTurnResult(
        content=render_message_content(final_message.content),
        citations=extract_knowledge_citations(result_messages),
        provenance=classify_provenance(tool_names),
        tools_used=tool_names,
    )
