"""Claude Sonnet 4.5 is retired: the bot defaults to Sonnet 5.5, without thinking."""

from app.chat import _thinking_off
from app.config import load_config


def test_default_model(monkeypatch):
    monkeypatch.delenv("CLAUDE_MODEL", raising=False)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    monkeypatch.setenv("OWNER_TELEGRAM_ID", "1")
    assert load_config().model == "claude-sonnet-5-5"


def test_thinking_off():
    assert _thinking_off("claude-sonnet-5-5") == {"thinking": {"type": "between_tools"}}
    assert _thinking_off("claude-haiku-4-5") == {}


def test_chat_reads_only_text_blocks_and_sends_no_temperature(monkeypatch):
    """A thinking block in front of the text must not reach the user; every call turns thinking off."""
    import asyncio
    from types import SimpleNamespace

    import app.chat as chat

    calls = []

    class FakeMessages:
        async def create(self, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                stop_reason="end_turn",
                content=[
                    SimpleNamespace(type="thinking", thinking="internal", signature="s", text="LEAK"),
                    SimpleNamespace(type="text", text="hello"),
                ],
            )

    class FakeClient:
        def __init__(self, **_):
            self.messages = FakeMessages()

    async def nothing(*_a, **_k):
        return ""

    async def no_history(*_a, **_k):
        return []

    monkeypatch.setattr(chat.anthropic, "AsyncAnthropic", FakeClient)
    monkeypatch.setattr(chat, "_load_context", nothing)
    monkeypatch.setattr(chat, "_load_history", no_history)
    monkeypatch.setattr(chat, "_save_message", nothing)
    monkeypatch.setattr(
        chat,
        "load_config",
        lambda: SimpleNamespace(anthropic_api_key="k", system_prompt="s", model="claude-sonnet-5-5"),
    )

    text, tool_calls = asyncio.run(chat.chat_response("hi", 1))

    assert text == "hello"
    assert tool_calls == []
    assert calls and all(c["thinking"] == {"type": "between_tools"} for c in calls)
    assert all("temperature" not in c for c in calls)


def test_tool_loop_keeps_thinking_off_and_returns_final_text(monkeypatch):
    """The follow-up call after a tool result must also turn thinking off, and the final text is what the user gets."""
    import asyncio
    from types import SimpleNamespace

    import app.chat as chat

    calls = []
    replies = [
        SimpleNamespace(
            stop_reason="tool_use",
            content=[SimpleNamespace(type="tool_use", id="tu_1", name="save_fact", input={"fact": "x"})],
        ),
        SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="saved")]),
    ]

    class FakeMessages:
        async def create(self, **kwargs):
            calls.append(kwargs)
            return replies[len(calls) - 1]

    class FakeClient:
        def __init__(self, **_):
            self.messages = FakeMessages()

    async def nothing(*_a, **_k):
        return ""

    async def no_history(*_a, **_k):
        return []

    async def tool(*_a, **_k):
        return '{"ok": true}'

    monkeypatch.setattr(chat.anthropic, "AsyncAnthropic", FakeClient)
    monkeypatch.setattr(chat, "_load_context", nothing)
    monkeypatch.setattr(chat, "_load_history", no_history)
    monkeypatch.setattr(chat, "_save_message", nothing)
    monkeypatch.setattr(chat, "_execute_tool", tool)
    monkeypatch.setattr(
        chat,
        "load_config",
        lambda: SimpleNamespace(anthropic_api_key="k", system_prompt="s", model="claude-sonnet-5-5"),
    )

    text, tool_calls = asyncio.run(chat.chat_response("remember x", 1))

    assert text == "saved"
    assert tool_calls == [{"name": "save_fact", "result": {"ok": True}}]
    assert len(calls) == 2
    assert all(c["thinking"] == {"type": "between_tools"} and "temperature" not in c for c in calls)
    # The assistant turn goes back unchanged, followed by the tool result.
    assert calls[1]["messages"][-2]["content"] is replies[0].content
    assert calls[1]["messages"][-1]["content"][0]["tool_use_id"] == "tu_1"
