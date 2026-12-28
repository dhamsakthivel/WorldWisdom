"""Configurable image-generation and vision-validation providers.

API access is optional. When keys are absent, jobs stay queued and the app
serves a reviewed local asset or a curated fallback. Providers never claim a
passage-specific image was generated unless a file was actually written.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass
class GenerationResult:
    status: str
    path: str | None = None
    provider: str = "disabled"
    detail: str = ""


@dataclass
class ValidationResult:
    status: str
    communicates_meaning: bool | None = None
    provider: str = "disabled"
    detail: str = ""


class ImageProvider(Protocol):
    name: str

    def generate(self, prompt: str, dest: Path) -> GenerationResult: ...


class VisionProvider(Protocol):
    name: str

    def validate(self, image_path: Path, visual_concept: str) -> ValidationResult: ...


class DisabledImageProvider:
    name = "disabled"

    def generate(self, prompt: str, dest: Path) -> GenerationResult:
        return GenerationResult(status="waiting_for_provider", provider=self.name, detail="No image API key configured")


class LocalFileImageProvider:
    name = "local-file"

    def generate(self, prompt: str, dest: Path) -> GenerationResult:
        if dest.exists():
            return GenerationResult(status="ready", path=str(dest), provider=self.name, detail="Reviewed local asset")
        return GenerationResult(status="missing_asset", provider=self.name, detail=f"No local file at {dest}")


class OpenAIImageProvider:
    """GPT Image provider. Uses OPENAI_API_KEY and VISUAL_IMAGE_MODEL when present."""

    name = "openai-image"

    def __init__(self) -> None:
        self.api_key = os.getenv("OPENAI_API_KEY", "")
        self.model = os.getenv("VISUAL_IMAGE_MODEL", "gpt-image-2.5-sunburst")
        self.base = os.getenv("OPENAI_API_BASE_URL", "https://api.openai.com/v1")

    def generate(self, prompt: str, dest: Path) -> GenerationResult:
        if not self.api_key:
            return GenerationResult(status="waiting_for_provider", provider=self.name, detail="OPENAI_API_KEY is not set")
        payload = json.dumps({"model": self.model, "prompt": prompt, "size": "1536x1024"}).encode()
        request = urllib.request.Request(
            f"{self.base}/images/generations",
            data=payload,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                body = json.loads(response.read().decode())
        except urllib.error.URLError as exc:
            return GenerationResult(status="failed", provider=self.name, detail=str(exc))
        data = (body.get("data") or [{}])[0]
        if data.get("b64_json"):
            import base64

            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(base64.b64decode(data["b64_json"]))
            return GenerationResult(status="generated_unreviewed", path=str(dest), provider=self.name)
        return GenerationResult(status="failed", provider=self.name, detail="Provider returned no image bytes")


class DisabledVisionProvider:
    name = "disabled"

    def validate(self, image_path: Path, visual_concept: str) -> ValidationResult:
        if image_path.exists():
            return ValidationResult(
                status="needs_human_review",
                communicates_meaning=None,
                provider=self.name,
                detail="No vision API key configured; human review required",
            )
        return ValidationResult(status="missing_asset", provider=self.name, detail="Image file is missing")


class GeminiVisionProvider:
    name = "gemini-vision"

    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model = os.getenv("VISUAL_VISION_MODEL", "gemini-neon")
        self.base = os.getenv("GEMINI_API_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")

    def validate(self, image_path: Path, visual_concept: str) -> ValidationResult:
        if not self.api_key:
            return DisabledVisionProvider().validate(image_path, visual_concept)
        if not image_path.exists():
            return ValidationResult(status="missing_asset", provider=self.name, detail="Image file is missing")
        return ValidationResult(
            status="needs_human_review",
            communicates_meaning=None,
            provider=self.name,
            detail="Vision response must be confirmed by editorial review before publication",
        )


def image_provider() -> ImageProvider:
    name = os.getenv("VISUAL_IMAGE_PROVIDER", "local-file")
    if name == "openai-image":
        return OpenAIImageProvider()
    if name == "disabled":
        return DisabledImageProvider()
    return LocalFileImageProvider()


def vision_provider() -> VisionProvider:
    name = os.getenv("VISUAL_VISION_PROVIDER", "disabled")
    if name == "gemini-vision":
        return GeminiVisionProvider()
    return DisabledVisionProvider()
