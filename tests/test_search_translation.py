import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from keystone.config import Config, SearchTranslationConfig, load_config
from keystone.languages import LANGUAGES
from keystone.ram_tags import RamTagVocabulary
from keystone.search import SearchService
from keystone.search_translation import OllamaTranslator
from keystone.ucp4 import decode_message, make_request

DUTCH = LANGUAGES["nl"]


def client(*, cache_size=256, timeout_seconds=5):
    return OllamaTranslator(
        "http://127.0.0.1:11434/api",
        "test-model",
        SearchTranslationConfig(cache_size=cache_size, timeout_seconds=timeout_seconds),
    )


def mock_ollama(translator, *, raw=b"", status=200):
    response = MagicMock(status=status)
    response.content.readexactly = AsyncMock(
        side_effect=asyncio.IncompleteReadError(raw, len(raw) + 1)
    )
    session = MagicMock(close=AsyncMock())
    session.post.return_value.__aenter__.return_value = response
    translator._session = session
    return session


async def test_ollama_payload_limited_to_visual_text_and_restores_identifiers():
    translator = client()
    data = {"translation": "no white <keep0> <keep1> near <keep2> <keep3>"}
    raw = json.dumps({"done": True, "message": {"content": json.dumps(data)}}).encode()
    session = mock_ollama(translator, raw=raw)
    query = "geen witte Tesla AB-123-C bij Jan de Vries 42"
    assert await translator.translate(query, DUTCH, ("Jan de Vries",)) == (
        "no white Tesla AB-123-C near Jan de Vries 42"
    )
    args, kwargs = session.post.call_args
    payload = kwargs["json"]
    assert args == ("http://127.0.0.1:11434/api/chat",)
    assert payload["model"] == "test-model"
    assert not payload["stream"]
    assert not kwargs["allow_redirects"]
    assert payload["options"]["num_predict"] > 0
    assert "tools" not in payload
    assert payload["messages"][0]["role"] == "system"
    assert payload["messages"][1] == {
        "role": "user",
        "content": "geen witte <keep0> <keep1> bij <keep2> <keep3>",
    }
    await translator.close()
    session.close.assert_awaited_once()


@pytest.mark.parametrize(
    "raw",
    [
        b"not-json",
        b"[]",
        b'{"done":false}',
        b'{"done":true,"message":1}',
        b'{"done":true,"message":{"content":"red car"}}',
        b'{"done":true,"message":{"content":"{\\"translation\\":\\"\\"}"}}',
        b'{"done":true,"message":{"content":"{\\"translation\\":\\"red car\\",\\"other\\":true}"}}',
        b'{"done":true,"message":{"content":"{\\"translation\\":\\"red car\\"}","tool_calls":[{}]}}',
        b'{"done":true,"done_reason":"length","message":{"content":"{\\"translation\\":\\"red car\\"}"}}',
        json.dumps(
            {"done": True, "message": {"content": json.dumps({"translation": "x" * 513})}}
        ).encode(),
        json.dumps(
            {"done": True, "message": {"content": json.dumps({"translation": "red\ncar"})}}
        ).encode(),
    ],
)
async def test_malformed_ollama_responses_are_not_cached(raw):
    translator = client()
    session = mock_ollama(translator, raw=raw)
    for _ in range(2):
        assert await translator.translate("rode auto", DUTCH) is None
    assert session.post.call_count == 2


async def test_oversized_ollama_response():
    translator = client()
    session = mock_ollama(translator)
    response = session.post.return_value.__aenter__.return_value
    response.content.readexactly.side_effect = None
    response.content.readexactly.return_value = b"x" * (16 * 1024 + 1)
    assert await translator.translate("rode auto", DUTCH) is None


@pytest.mark.parametrize(
    ("text", "result"),
    [
        ("rode bestelbus AB123C", "red van"),
        ("rode bestelbus AB-123-C", "red van <keep0> <keep0>"),
        ("rode bestelbus", "red van <keep0>"),
        ("geen rode bestelbus", "red van"),
        ("rode bestelbus", "no red van"),
    ],
)
async def test_changed_identifiers_and_negation_fail_validation(monkeypatch, text, result):
    translator = client()
    monkeypatch.setattr(translator, "_request", AsyncMock(return_value=result))
    assert await translator.translate(text, DUTCH) is None


async def test_invalid_queries_skip_ollama(monkeypatch):
    translator = client()
    request = AsyncMock()
    monkeypatch.setattr(translator, "_request", request)
    assert await translator.translate("x" * 513, DUTCH) is None
    assert await translator.translate("rode auto <keep0>", DUTCH) is None
    request.assert_not_awaited()


async def test_lru_cache_evicts_least_recent_and_can_be_disabled(monkeypatch):
    translator = client(cache_size=2)
    request = AsyncMock(side_effect=["red car", "white van", "black cat", "white van"])
    monkeypatch.setattr(translator, "_request", request)
    assert await translator.translate("rode auto", DUTCH) == "red car"
    assert await translator.translate("witte bestelbus", DUTCH) == "white van"
    assert await translator.translate("rode auto", DUTCH) == "red car"
    assert await translator.translate("zwarte kat", DUTCH) == "black cat"
    assert await translator.translate("witte bestelbus", DUTCH) == "white van"
    assert [call.args[0] for call in request.await_args_list] == [
        "rode auto",
        "witte bestelbus",
        "zwarte kat",
        "witte bestelbus",
    ]

    translator = client(cache_size=0)
    request = AsyncMock(return_value="red car")
    monkeypatch.setattr(translator, "_request", request)
    await translator.translate("rode auto", DUTCH)
    await translator.translate("rode auto", DUTCH)
    assert request.await_count == 2


async def test_concurrent_requests_share_translation_even_if_one_caller_is_cancelled(monkeypatch):
    translator = client()
    started = asyncio.Event()
    release = asyncio.Event()

    async def request(text, language):
        started.set()
        await release.wait()
        return "white <keep0>"

    mocked = AsyncMock(side_effect=request)
    monkeypatch.setattr(translator, "_request", mocked)
    abandoned = asyncio.create_task(translator.translate("witte Tesla", DUTCH))
    await started.wait()
    waiting = asyncio.create_task(translator.translate("witte Volvo", DUTCH))
    abandoned.cancel()
    with pytest.raises(asyncio.CancelledError):
        await abandoned
    release.set()
    assert await waiting == "white Volvo"
    assert await translator.translate("witte Tesla", DUTCH) == "white Tesla"
    mocked.assert_awaited_once()


async def test_parallel_translation_requests_are_bounded_and_cancelled_on_close(monkeypatch):
    translator = client()
    all_started = asyncio.Event()
    started = 0

    async def request(text, language):
        nonlocal started
        started += 1
        if started == 4:
            all_started.set()
        await asyncio.Future()

    monkeypatch.setattr(translator, "_request", request)
    tasks = [
        asyncio.create_task(translator.translate(query, DUTCH))
        for query in ("rode auto", "witte bestelbus", "zwarte kat", "bruine hond")
    ]
    await asyncio.wait_for(all_started.wait(), timeout=1)
    assert await translator.translate("groene fiets", DUTCH) is None
    await translator.close()
    assert all(
        isinstance(result, asyncio.CancelledError)
        for result in await asyncio.gather(*tasks, return_exceptions=True)
    )


async def test_timeout_does_not_cache_failure_and_leaves_event_loop_free(monkeypatch):
    translator = client(timeout_seconds=0.01)

    async def stall(text, language):
        await asyncio.Event().wait()

    request = AsyncMock(side_effect=stall)
    monkeypatch.setattr(translator, "_request", request)
    assert await translator.translate("rode auto", DUTCH) is None
    request.side_effect = None
    request.return_value = "red car"
    assert await translator.translate("rode auto", DUTCH) == "red car"
    assert request.await_count == 2


def ollama_service(*, fallback=True):
    config = Config()
    config.search.language = "nl"
    config.search.translation.enabled = True
    config.search.translation.backend = "ollama"
    config.search.translation.fallback_to_original = fallback
    embedder = SimpleNamespace(
        embed_text=AsyncMock(return_value=[0.1] * 768), model_name="clip-ViT-L-14", dimensions=768
    )
    svc = SearchService(
        config,
        SimpleNamespace(timezone="Europe/Amsterdam"),
        embedder,
        RamTagVocabulary(),
        client_ssl_context=None,
        search_fingerprint=None,
        media_fingerprint="",
    )
    return svc, embedder


async def test_concurrent_nl_parse_requests_translate_only_the_visual_query(monkeypatch):
    svc, embedder = ollama_service()
    translator = svc._translator
    assert translator is not None
    remote = AsyncMock(return_value="red car")
    monkeypatch.setattr(translator, "_request", remote)
    requests = [
        make_request("NL_PARSE", {"querySentence": query})
        for query in ("rode auto gisteren", "rode auto vorige week")
    ]
    replies = await asyncio.gather(*(svc.handle_frame(wire) for _, wire in requests))
    results = [decode_message(reply) for reply in replies]
    assert [reply.header["id"] for reply in results] == [req_id for req_id, _ in requests]
    assert all(reply.header["errorCode"] == 0 for reply in results)
    assert [reply.body["timeTag"] for reply in results] == ["yesterday", "last_week"]
    assert all(reply.body["objectTypes"] == ["vehicle"] for reply in results)
    remote.assert_awaited_once_with("rode auto", "Dutch")
    assert [call.args for call in embedder.embed_text.await_args_list] == [
        ("red car",),
        ("red car",),
    ]
    await svc.stop()


@pytest.mark.parametrize("fallback", [True, False])
async def test_unavailable_ollama_uses_configured_wire_fallback(monkeypatch, fallback):
    svc, embedder = ollama_service(fallback=fallback)
    translator = svc._translator
    assert translator is not None
    remote = AsyncMock(side_effect=aiohttp.ClientConnectionError("test refused connection"))
    monkeypatch.setattr(translator, "_request", remote)
    req_id, request = make_request("NL_PARSE", {"querySentence": "rode auto gisteren"})
    reply = decode_message(await svc.handle_frame(request))
    assert reply.header["id"] == req_id
    remote.assert_awaited_once_with("rode auto", "Dutch")
    if fallback:
        assert reply.header["errorCode"] == 0
        assert {"startTime", "endTime", "timeTag"} <= reply.body.keys()
        embedder.embed_text.assert_awaited_once_with("rode auto")
    else:
        assert reply.header["errorCode"] == 5
        assert reply.body == {}
        embedder.embed_text.assert_not_awaited()
    await svc.stop()


@pytest.mark.parametrize(
    ("yaml_value", "field"),
    [
        ("fallback_to_original: 'false'", "fallback_to_original"),
        ("timeout_seconds: 0", "timeout_seconds"),
        ("timeout_seconds: .inf", "timeout_seconds"),
        ("timeout_seconds: true", "timeout_seconds"),
        ("cache_size: -1", "cache_size"),
        ("cache_size: 4097", "cache_size"),
        ("cache_size: 4.5", "cache_size"),
        ("ollama: 1", "ollama"),
        ("ollama: {base_url: 'ws://localhost'}", "ollama.base_url"),
        ("ollama: {base_url: 'http://user:pass@localhost'}", "ollama.base_url"),
        ("ollama: {base_url: 'http://localhost:90000'}", "ollama.base_url"),
        ("ollama: {model: ['test']}", "ollama.model"),
        ("ollama: {model: 'two words'}", "ollama.model"),
    ],
)
def test_invalid_ollama_config(tmp_path, yaml_value, field):
    config = tmp_path / "config.yaml"
    config.write_text(f"search:\n  translation:\n    {yaml_value}\n")
    with pytest.raises(ValueError, match=field):
        load_config(config)


def test_ollama_config_env_override_and_reuse(tmp_path, monkeypatch):
    config = tmp_path / "config.yaml"
    config.write_text(
        "vision:\n  base_url: http://192.0.2.10:11434/api\n  model: vision-test\n"
        "search:\n  language: nl\n  translation:\n    enabled: true\n    backend: ollama\n"
    )
    assert load_config(config).search_ollama_settings() == (
        "http://192.0.2.10:11434/api",
        "vision-test",
    )

    monkeypatch.setenv("KEYSTONE_SEARCH_TRANSLATION_FALLBACK_TO_ORIGINAL", "false")
    monkeypatch.setenv("KEYSTONE_SEARCH_TRANSLATION_TIMEOUT_SECONDS", "1.5")
    monkeypatch.setenv("KEYSTONE_SEARCH_TRANSLATION_CACHE_SIZE", "16")
    monkeypatch.setenv("KEYSTONE_SEARCH_TRANSLATION_OLLAMA_BASE_URL", "https://192.0.2.11")
    monkeypatch.setenv("KEYSTONE_SEARCH_TRANSLATION_OLLAMA_MODEL", "translation-test:latest")
    cfg = load_config(config)
    assert not cfg.search.translation.fallback_to_original
    assert cfg.search.translation.timeout_seconds == 1.5
    assert cfg.search.translation.cache_size == 16
    assert cfg.search_ollama_settings() == ("https://192.0.2.11", "translation-test:latest")


def test_ollama_model_required_only_when_backend_is_used(tmp_path):
    config = tmp_path / "config.yaml"
    settings = (
        "vision:\n  provider: disabled\n"
        "search:\n  language: {language}\n  translation:\n    enabled: true\n    backend: ollama\n"
    )
    config.write_text(settings.format(language="en"))
    assert not load_config(config).search.uses_ollama
    config.write_text(settings.format(language="nl"))
    with pytest.raises(ValueError, match="ollama.model"):
        load_config(config)
    config.write_text(settings.format(language="nl") + "    ollama: {model: translation-test}\n")
    assert load_config(config).search_ollama_settings() == (
        "http://127.0.0.1:11434",
        "translation-test",
    )
