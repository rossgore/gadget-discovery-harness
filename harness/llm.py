"""Pluggable LLM providers for Step 2 (Scan) and Step 3 (Propose).

Uses only the Python standard library so no provider SDK is required.
Supported providers:
  - openai:    Any OpenAI-compatible chat completions endpoint (OpenAI, Ollama, vLLM, OpenRouter).
  - anthropic: Anthropic Messages API.
  - command:   External shell command reading prompt JSON on stdin and writing JSON on stdout.
  - replay:    Deterministic replay from targets/<target>/replay/{scan,propose}.json.
"""
import json
import os
from pathlib import Path
import subprocess
import urllib.error
import urllib.request


class LLMError(RuntimeError):
    """Raised when an LLM provider call fails or returns invalid JSON."""


def _extract_json(text):
    """Parse a JSON object from raw model output, stripping code fences if present."""
    s = text.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        start = s.find("{")
        end = s.rfind("}")
        if start != -1 and end > start:
            try:
                return json.loads(s[start : end + 1])
            except json.JSONDecodeError as exc:
                raise LLMError(f"Could not parse JSON from model output: {exc}") from exc
        raise LLMError("Model output did not contain a JSON object.")


class BaseProvider:
    name = "base"

    def complete_json(self, step, system_prompt, user_prompt, metadata=None):
        raise NotImplementedError


class ReplayProvider(BaseProvider):
    """Replays recorded Step 2 and Step 3 JSON responses for deterministic verification."""

    name = "replay"

    def __init__(self, replay_dir):
        self.replay_dir = Path(replay_dir)

    def complete_json(self, step, system_prompt, user_prompt, metadata=None):
        filename = "scan.json" if step == "scan" else "propose.json"
        path = self.replay_dir / filename
        if not path.is_file():
            raise LLMError(f"Replay file not found: {path}")
        return json.loads(path.read_text(encoding="utf-8"))


class OpenAIProvider(BaseProvider):
    """OpenAI-compatible /v1/chat/completions provider (works with OpenAI, Ollama, vLLM)."""

    name = "openai"

    def __init__(self, api_key=None, base_url=None, model=None, timeout=120):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.base_url = (base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4.1")
        self.timeout = timeout
        if not self.api_key and "localhost" not in self.base_url and "127.0.0.1" not in self.base_url:
            raise LLMError("OPENAI_API_KEY is required for non-local OpenAI-compatible endpoints.")

    def complete_json(self, step, system_prompt, user_prompt, metadata=None):
        payload = {
            "model": self.model,
            "temperature": 0.0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise LLMError(f"OpenAI-compatible request failed: {exc}") from exc
        content = body["choices"][0]["message"]["content"]
        return _extract_json(content)


class AnthropicProvider(BaseProvider):
    """Anthropic Messages API provider."""

    name = "anthropic"

    def __init__(self, api_key=None, model=None, timeout=120):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self.timeout = timeout
        if not self.api_key:
            raise LLMError("ANTHROPIC_API_KEY is required for the anthropic provider.")

    def complete_json(self, step, system_prompt, user_prompt, metadata=None):
        payload = {
            "model": self.model,
            "max_tokens": 8192,
            "temperature": 0.0,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise LLMError(f"Anthropic request failed: {exc}") from exc
        text = "".join(b.get("text", "") for b in body.get("content", []) if b.get("type") == "text")
        return _extract_json(text)


class CommandProvider(BaseProvider):
    """Pipes structured prompt JSON to an external CLI command and parses JSON from stdout."""

    name = "command"

    def __init__(self, command, timeout=180):
        self.command = command
        self.timeout = timeout

    def complete_json(self, step, system_prompt, user_prompt, metadata=None):
        envelope = {
            "step": step,
            "system": system_prompt,
            "user": user_prompt,
            "metadata": metadata or {},
        }
        proc = subprocess.run(
            self.command,
            input=json.dumps(envelope).encode("utf-8"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=True,
            timeout=self.timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise LLMError(
                f"Command provider exited with {proc.returncode}: {proc.stderr.decode('utf-8', 'replace')}"
            )
        return _extract_json(proc.stdout.decode("utf-8"))


def make_provider(provider_name, replay_dir=None, model=None, base_url=None, llm_cmd=None):
    if provider_name == "replay":
        return ReplayProvider(replay_dir)
    if provider_name == "openai":
        return OpenAIProvider(base_url=base_url, model=model)
    if provider_name == "anthropic":
        return AnthropicProvider(model=model)
    if provider_name == "command":
        if not llm_cmd:
            raise LLMError("--llm-cmd is required when --provider=command.")
        return CommandProvider(llm_cmd)
    raise LLMError(f"Unknown provider: {provider_name}")
