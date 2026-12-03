# ArrakisEngine — Chess Coaching AI
# Copyright (C) 2026 Bernard Leong
# Licensed under AGPL-3.0. See LICENSE file.

"""Tests for unified LLM provider abstraction."""

import os
from unittest.mock import patch, MagicMock

import pytest

from src.llm_providers import (
    PROVIDER_REGISTRY,
    VALID_PROVIDERS,
    _strip_thinking_tags,
    _effort_for,
    _call_anthropic,
    _call_openai_responses,
    resolve_model,
    call_provider,
    get_available_providers,
)


# ── Registry ─────────────────────────────────────────────


class TestProviderRegistry:
    """Verify the provider registry is complete and well-formed."""

    REQUIRED_KEYS = {
        "display_name", "sdk_type", "default_model", "env_var",
        "base_url", "default_timeout", "config_model_key", "group", "color",
    }

    def test_has_all_eight_providers(self):
        expected = {"claude", "fable", "openai", "gemini", "grok", "mistral", "deepseek", "qwen", "ollama"}
        assert set(PROVIDER_REGISTRY.keys()) == expected

    def test_valid_providers_matches_registry(self):
        assert VALID_PROVIDERS == set(PROVIDER_REGISTRY.keys())

    @pytest.mark.parametrize("slug", list(PROVIDER_REGISTRY.keys()))
    def test_provider_has_required_keys(self, slug):
        entry = PROVIDER_REGISTRY[slug]
        missing = self.REQUIRED_KEYS - set(entry.keys())
        assert not missing, f"{slug} missing keys: {missing}"

    def test_ollama_has_no_env_var(self):
        assert PROVIDER_REGISTRY["ollama"]["env_var"] is None

    def test_cloud_providers_have_env_vars(self):
        cloud = [s for s, r in PROVIDER_REGISTRY.items() if r["group"] == "cloud"]
        for slug in cloud:
            assert PROVIDER_REGISTRY[slug]["env_var"] is not None, f"{slug} missing env_var"

    @pytest.mark.parametrize("slug", list(PROVIDER_REGISTRY.keys()))
    def test_timeout_is_positive(self, slug):
        assert PROVIDER_REGISTRY[slug]["default_timeout"] > 0

    def test_openai_timeout_at_least_600s(self):
        # v1.8.1 regression lock: gpt-6.2-astra is a deep-reasoning model and the
        # ~6200-token coaching prompt (history + trajectory injection) regularly
        # takes 2-5 minutes end-to-end. Live verification on Bernard's DB clocked
        # 5min02s on Evan's game 954. The 300s floor matches Claude/DeepSeek/Gemini
        # but is still too tight in practice — 600s gives real headroom.
        assert PROVIDER_REGISTRY["openai"]["default_timeout"] >= 600.0


# ── Thinking tag stripping ───────────────────────────────


class TestStripThinkingTags:
    """Verify <think> block removal for reasoning models."""

    def test_strips_simple_think_block(self):
        text = '<think>internal reasoning</think>{"key": "value"}'
        assert _strip_thinking_tags(text) == '{"key": "value"}'

    def test_strips_multiline_think_block(self):
        text = '<think>\nline1\nline2\n</think>\n{"result": true}'
        assert _strip_thinking_tags(text).startswith('{"result"')

    def test_preserves_text_without_think_tags(self):
        text = '{"key": "value"}'
        assert _strip_thinking_tags(text) == text

    def test_strips_multiple_think_blocks(self):
        text = '<think>a</think>hello<think>b</think>world'
        assert _strip_thinking_tags(text) == "helloworld"

    def test_handles_empty_think_block(self):
        text = '<think></think>{"ok": true}'
        assert _strip_thinking_tags(text) == '{"ok": true}'

    def test_handles_empty_string(self):
        assert _strip_thinking_tags("") == ""


# ── Model resolution ────────────────────────────────────


class TestResolveModel:
    """Verify model resolution priority: explicit > config > default."""

    def test_explicit_model_wins(self):
        result = resolve_model("claude", "my-custom-model")
        assert result == "my-custom-model"

    def test_config_model_wins_over_default(self):
        config = {"anthropic_model": "claude-sonnet-4-5-20250514"}
        result = resolve_model("claude", None, config)
        assert result == "claude-sonnet-4-5-20250514"

    def test_default_model_used_when_no_config(self):
        result = resolve_model("claude", None, None)
        assert result == "claude-opus-5-5"

    def test_default_model_used_when_config_key_missing(self):
        result = resolve_model("claude", None, {"openai_model": "gpt-6.2-astra"})
        assert result == "claude-opus-5-5"

    def test_unknown_provider_raises(self):
        with pytest.raises(ValueError, match="Unknown provider"):
            resolve_model("nonexistent", None)

    @pytest.mark.parametrize("slug", list(PROVIDER_REGISTRY.keys()))
    def test_all_providers_resolve_default(self, slug):
        result = resolve_model(slug, None, None)
        assert result == PROVIDER_REGISTRY[slug]["default_model"]


# ── call_provider dispatch ──────────────────────────────


class TestCallProvider:
    """Verify call_provider dispatches correctly and validates inputs."""

    def test_unknown_provider_raises(self):
        with pytest.raises(ValueError, match="Unknown provider"):
            call_provider("nonexistent", "prompt")

    @patch.dict(os.environ, {}, clear=False)
    def test_missing_api_key_raises(self):
        # Ensure the key is NOT set
        os.environ.pop("ARRAKIS_ANTHROPIC_API_KEY", None)
        with pytest.raises(ValueError, match="not set"):
            call_provider("claude", "prompt")

    @patch("src.llm_providers._call_anthropic")
    @patch.dict(os.environ, {"ARRAKIS_ANTHROPIC_API_KEY": "test-key"})
    def test_dispatches_to_anthropic(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("claude", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()

    @patch("src.llm_providers._call_openai_responses")
    @patch.dict(os.environ, {"ARRAKIS_OPENAI_API_KEY": "test-key"})
    def test_dispatches_to_openai_responses(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("openai", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()

    @patch("src.llm_providers._call_openai_chat")
    @patch.dict(os.environ, {"ARRAKIS_XAI_API_KEY": "test-key"})
    def test_dispatches_to_openai_chat_for_grok(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("grok", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()

    @patch("src.llm_providers._call_openai_chat")
    def test_ollama_needs_no_api_key(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("ollama", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()

    @patch("src.llm_providers._call_google_genai")
    @patch.dict(os.environ, {"ARRAKIS_GOOGLE_API_KEY": "test-key"})
    def test_dispatches_to_google_genai(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("gemini", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()

    @patch("src.llm_providers._call_mistral")
    @patch.dict(os.environ, {"ARRAKIS_MISTRAL_API_KEY": "test-key"})
    def test_dispatches_to_mistral(self, mock_call):
        mock_call.return_value = '{"result": "ok"}'
        result = call_provider("mistral", "prompt")
        assert result == '{"result": "ok"}'
        mock_call.assert_called_once()


# ── get_available_providers ─────────────────────────────


class TestGetAvailableProviders:
    """Verify provider availability listing."""

    def test_returns_all_nine_options(self):
        # 8 providers; Anthropic has two entries (claude + fable, v1.36.0).
        providers = get_available_providers()
        assert len(providers) == 9

    def test_each_provider_has_required_fields(self):
        providers = get_available_providers()
        required = {"slug", "display_name", "group", "color", "configured", "model", "env_var"}
        for p in providers:
            missing = required - set(p.keys())
            assert not missing, f"{p['slug']} missing fields: {missing}"

    @patch.dict(os.environ, {"ARRAKIS_ANTHROPIC_API_KEY": "test"}, clear=False)
    def test_configured_when_key_present(self):
        providers = get_available_providers()
        claude = next(p for p in providers if p["slug"] == "claude")
        assert claude["configured"] is True

    @patch.dict(os.environ, {}, clear=False)
    def test_not_configured_when_key_absent(self):
        os.environ.pop("ARRAKIS_ANTHROPIC_API_KEY", None)
        providers = get_available_providers()
        claude = next(p for p in providers if p["slug"] == "claude")
        assert claude["configured"] is False

    def test_ollama_always_configured(self):
        providers = get_available_providers()
        ollama = next(p for p in providers if p["slug"] == "ollama")
        assert ollama["configured"] is True


# ── Reasoning effort (v1.27.0) ───────────────────────────


class TestReasoningEffort:
    """Configurable reasoning effort: clamp per provider + reaches the SDK call."""

    @pytest.mark.parametrize("provider,effort,expected", [
        ("claude", "xhigh", "xhigh"),
        ("claude", "max", "max"),
        ("claude", "low", "low"),
        ("fable", "max", "max"),           # v1.36.0: same scale as Claude
        ("fable", "medium", "medium"),
        ("openai", "xhigh", "xhigh"),
        ("openai", "max", "xhigh"),        # OpenAI scale tops out at xhigh
        ("mistral", "xhigh", "high"),      # Mistral caps at high
        ("mistral", "max", "high"),
        ("mistral", "medium", "medium"),
        ("grok", "xhigh", None),           # no compatible knob
        ("gemini", "xhigh", None),
        ("deepseek", "xhigh", None),
        ("qwen", "xhigh", None),
        ("ollama", "xhigh", None),
        ("claude", None, None),
        ("claude", "", None),
    ])
    def test_effort_for_clamps(self, provider, effort, expected):
        assert _effort_for(provider, effort) == expected

    def _fake_anthropic(self):
        client = MagicMock()
        block = MagicMock()
        block.type = "text"
        block.text = "ok"
        client.messages.create.return_value.content = [block]
        return client

    def test_anthropic_passes_output_config_effort(self):
        client = self._fake_anthropic()
        with patch("anthropic.Anthropic", return_value=client):
            _call_anthropic("prompt", "claude-opus-5-5", "key", effort="xhigh")
        kwargs = client.messages.create.call_args.kwargs
        assert kwargs["output_config"] == {"effort": "xhigh"}
        assert kwargs["thinking"] == {"type": "adaptive"}  # kept

    def test_anthropic_omits_output_config_when_no_effort(self):
        client = self._fake_anthropic()
        with patch("anthropic.Anthropic", return_value=client):
            _call_anthropic("prompt", "claude-opus-5-5", "key", effort=None)
        assert "output_config" not in client.messages.create.call_args.kwargs

    def test_anthropic_refusal_is_named_not_no_text_content(self):
        """v1.33.0: an Opus 5.5 classifier decline must say so."""
        client = MagicMock()
        resp = client.messages.create.return_value
        resp.stop_reason = "refusal"
        resp.stop_details.category = "bio"
        resp.content = []
        with patch("anthropic.Anthropic", return_value=client):
            with pytest.raises(RuntimeError, match=r"declined.*bio"):
                _call_anthropic("prompt", "claude-opus-5-5", "key")

    def test_openai_responses_passes_reasoning_effort(self):
        client = MagicMock()
        client.responses.create.return_value.output_text = "ok"
        with patch("openai.OpenAI", return_value=client):
            _call_openai_responses("prompt", "gpt-6.2-astra", "key", effort="xhigh")
        assert client.responses.create.call_args.kwargs["reasoning"] == {"effort": "xhigh"}

    # ── v1.32.1: truncated-response handling ─────────────────────────
    #
    # Reasoning models spend output budget on thinking before answering, so a
    # long coaching prompt could exhaust the (previously unset) output cap and
    # return PARTIAL JSON in `output_text`. That parsed as invalid JSON
    # downstream and was misdiagnosed as a permanent bad reply.

    def test_openai_responses_sets_max_output_tokens(self):
        from src.llm_providers import OPENAI_MAX_OUTPUT_TOKENS
        client = MagicMock()
        client.responses.create.return_value.output_text = "ok"
        client.responses.create.return_value.status = "completed"
        with patch("openai.OpenAI", return_value=client):
            _call_openai_responses("prompt", "gpt-6.2-astra", "key")
        kwargs = client.responses.create.call_args.kwargs
        assert kwargs["max_output_tokens"] == OPENAI_MAX_OUTPUT_TOKENS

    def test_openai_incomplete_response_raises_with_reason(self):
        from src.llm_providers import TruncatedResponseError
        client = MagicMock()
        resp = client.responses.create.return_value
        resp.status = "incomplete"
        resp.incomplete_details.reason = "max_output_tokens"
        # A truncated response still carries partial text — the bug was
        # returning it as if it were a complete answer.
        resp.output_text = '{"narrative": "half a sen'

        with patch("openai.OpenAI", return_value=client):
            with pytest.raises(TruncatedResponseError) as exc:
                _call_openai_responses("prompt", "gpt-6.2-astra", "key")
        assert "max_output_tokens" in str(exc.value)

    def test_openai_completed_response_returns_text(self):
        client = MagicMock()
        resp = client.responses.create.return_value
        resp.status = "completed"
        resp.output_text = '{"ok": true}'
        with patch("openai.OpenAI", return_value=client):
            out = _call_openai_responses("prompt", "gpt-6.2-astra", "key")
        assert out == '{"ok": true}'

    def test_call_provider_claude_applies_config_effort(self):
        """End-to-end dispatch: coaching_config.reasoning_effort reaches the call."""
        client = self._fake_anthropic()
        with patch("anthropic.Anthropic", return_value=client), \
             patch.dict(os.environ, {"ARRAKIS_ANTHROPIC_API_KEY": "k"}):
            call_provider("claude", "prompt",
                          coaching_config={"reasoning_effort": "max"})
        assert client.messages.create.call_args.kwargs["output_config"] == {"effort": "max"}

    def test_call_provider_default_effort_is_medium(self):
        """No reasoning_effort in config → defaults to medium (v1.27.2)."""
        client = self._fake_anthropic()
        with patch("anthropic.Anthropic", return_value=client), \
             patch.dict(os.environ, {"ARRAKIS_ANTHROPIC_API_KEY": "k"}):
            call_provider("claude", "prompt", coaching_config={})
        assert client.messages.create.call_args.kwargs["output_config"] == {"effort": "medium"}


class TestDefaultProviderIsClaude:
    """v1.35.0: Claude (Opus 5.5) is the default provider everywhere. The
    Recent Form Review path used to fall back to ChatGPT while everything
    else fell back to Claude; lock them together."""

    def test_function_defaults_agree(self):
        import inspect
        from src.coach import coach_pending
        from src.patterns import compute_recent_form_review, generate_trend_summary
        for fn in (coach_pending, compute_recent_form_review, generate_trend_summary):
            assert inspect.signature(fn).parameters["provider"].default == "claude", fn.__name__

    def test_no_hardcoded_openai_fallback_remains(self):
        import pathlib, re
        root = pathlib.Path(__file__).resolve().parent.parent
        for rel in ("main.py", "src/dashboard_server.py", "src/scheduler.py", "src/coach.py"):
            text = (root / rel).read_text()
            assert not re.search(r'default_provider", "openai"|"provider", "openai"\)', text), rel


class TestClaudeFableOption:
    """v1.36.0: Claude Fable is a second, opt-in Anthropic option."""

    def test_fable_uses_the_anthropic_key_and_sdk(self):
        fable, claude = PROVIDER_REGISTRY["fable"], PROVIDER_REGISTRY["claude"]
        assert fable["sdk_type"] == claude["sdk_type"] == "anthropic"
        assert fable["env_var"] == claude["env_var"]
        assert fable["default_model"] == "claude-fable-5-2"

    def test_fable_model_is_configured_separately_from_opus(self):
        cfg = {"anthropic_model": "claude-opus-5-5", "fable_model": "claude-fable-5-1"}
        assert resolve_model("fable", None, cfg) == "claude-fable-5-1"
        assert resolve_model("claude", None, cfg) == "claude-opus-5-5"
        assert resolve_model("fable", None, {}) == "claude-fable-5-2"

    def test_fable_is_not_the_default_provider(self):
        import inspect
        from src.coach import coach_pending
        assert inspect.signature(coach_pending).parameters["provider"].default == "claude"

    def test_fable_dispatches_to_the_anthropic_call(self, monkeypatch):
        monkeypatch.setenv("ARRAKIS_ANTHROPIC_API_KEY", "k")
        with patch("src.llm_providers._call_anthropic", return_value="{}") as m:
            call_provider("fable", "prompt", coaching_config={"reasoning_effort": "high"})
        args, kwargs = m.call_args
        assert args[1] == "claude-fable-5-2"
        assert args[3] == 600.0            # longer turns than Opus
        assert kwargs["effort"] == "high"
