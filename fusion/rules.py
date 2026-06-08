from .schema import FusionInput, clamp_score

HIGH_RISK_KEYWORDS = {
    "Polizei",
    "Bundespolizei",
    "Europol",
    "Staatsanwaltschaft",
    "Geldwäsche",
    "Haftbefehl",
    "Konto gesperrt",
    "Sicherheitskonto",
    "überweisen",
    "Überweisung",
    "TAN",
    "PIN",
    "Passwort",
    "Bildschirm teilen",
    "AnyDesk",
    "TeamViewer",
    "niemandem erzählen",
}


def risk_level(score: float) -> str:
    if score >= 0.85:
        return "critical"
    if score >= 0.70:
        return "high"
    if score >= 0.40:
        return "medium"
    return "low"


def matched_high_risk_keywords(keywords: list[str]) -> list[str]:
    return [keyword for keyword in keywords if keyword in HIGH_RISK_KEYWORDS]


def apply_high_risk_rules(score: float, fusion_input: FusionInput) -> float:
    text = fusion_input.text_result
    metadata = fusion_input.metadata_result
    matched_keywords = matched_high_risk_keywords(text.keywords)

    adjusted = score

    if text.risk >= 0.80 and matched_keywords:
        adjusted = max(adjusted, 0.85)

    if text.risk >= 0.70 and "TAN" in matched_keywords:
        adjusted = max(adjusted, 0.80)

    if metadata.unknown_number and metadata.country_mismatch and text.risk >= 0.60:
        adjusted += 0.08

    if metadata.call_duration < 20 and matched_keywords:
        adjusted += 0.05

    return clamp_score(adjusted)


def collect_evidence(fusion_input: FusionInput, metadata_risk: float) -> list[str]:
    evidence: list[str] = []
    text = fusion_input.text_result
    audio = fusion_input.audio_result
    metadata = fusion_input.metadata_result
    matched_keywords = matched_high_risk_keywords(text.keywords)

    if matched_keywords:
        evidence.append("Textrisiko-Begriffe erkannt: " + ", ".join(matched_keywords))

    if text.risk >= 0.70:
        evidence.append(f"Textmodell meldet hohes Risiko: {text.risk:.2f}")

    if audio.risk >= 0.65:
        evidence.append(f"音频模型风险较高: {audio.risk:.2f}")

    if metadata.unknown_number:
        evidence.append("来电号码为陌生号码")

    if metadata.country_mismatch:
        evidence.append("号码归属地或国家与用户信息不一致")

    if metadata.night_call:
        evidence.append("通话发生在夜间")

    if metadata.call_duration > 120:
        evidence.append("通话持续时间较长")
    elif metadata.call_duration and metadata.call_duration < 15:
        evidence.append("短时间内出现风险信号")

    if metadata_risk >= 0.50:
        evidence.append(f"通话元数据风险较高: {metadata_risk:.2f}")

    return evidence
