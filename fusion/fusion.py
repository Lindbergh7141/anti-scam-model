from typing import Any

from .metadata import compute_metadata_risk
from .rules import apply_high_risk_rules, collect_evidence, risk_level
from .schema import FusionOutput, clamp_score, parse_payload


TEXT_WEIGHT = 0.60
AUDIO_WEIGHT = 0.25
METADATA_WEIGHT = 0.15


def fuse_risk(payload: dict[str, Any]) -> dict[str, Any]:
    fusion_input = parse_payload(payload)

    text_risk = clamp_score(fusion_input.text_result.risk)
    audio_risk = clamp_score(fusion_input.audio_result.risk)
    metadata_risk = compute_metadata_risk(fusion_input.metadata_result)

    base_score = (
        TEXT_WEIGHT * text_risk
        + AUDIO_WEIGHT * audio_risk
        + METADATA_WEIGHT * metadata_risk
    )
    final_risk = apply_high_risk_rules(base_score, fusion_input)

    output = FusionOutput(
        call_id=fusion_input.call_id,
        final_risk=round(final_risk, 4),
        risk_level=risk_level(final_risk),
        signals={
            "text": round(text_risk, 4),
            "audio": round(audio_risk, 4),
            "metadata": round(metadata_risk, 4),
        },
        evidence=collect_evidence(fusion_input, metadata_risk),
    )
    return {
        "call_id": output.call_id,
        "final_risk": output.final_risk,
        "risk_level": output.risk_level,
        "signals": output.signals,
        "evidence": output.evidence,
    }
