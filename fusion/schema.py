from dataclasses import dataclass, field
from typing import Any


@dataclass
class TextResult:
    risk: float
    confidence: float = 1.0
    keywords: list[str] = field(default_factory=list)
    embedding: list[float] = field(default_factory=list)


@dataclass
class AudioResult:
    risk: float
    confidence: float = 1.0
    speech_rate: float | None = None
    pitch_variance: float | None = None
    pause_ratio: float | None = None


@dataclass
class MetadataResult:
    unknown_number: bool = False
    country_mismatch: bool = False
    night_call: bool = False
    call_duration: int = 0


@dataclass
class FusionInput:
    call_id: str
    text_result: TextResult
    audio_result: AudioResult
    metadata_result: MetadataResult


@dataclass
class FusionOutput:
    call_id: str
    final_risk: float
    risk_level: str
    signals: dict[str, float]
    evidence: list[str]


def clamp_score(value: float) -> float:
    return max(0.0, min(float(value), 1.0))


def parse_payload(payload: dict[str, Any]) -> FusionInput:
    return FusionInput(
        call_id=str(payload.get("call_id", "")),
        text_result=TextResult(**payload.get("text_result", {})),
        audio_result=AudioResult(**payload.get("audio_result", {})),
        metadata_result=MetadataResult(**payload.get("metadata_result", {})),
    )
