from .schema import MetadataResult, clamp_score


def compute_metadata_risk(metadata: MetadataResult) -> float:
    score = 0.0

    if metadata.unknown_number:
        score += 0.25

    if metadata.country_mismatch:
        score += 0.30

    if metadata.night_call:
        score += 0.10

    if metadata.call_duration < 15:
        score += 0.05
    elif metadata.call_duration > 120:
        score += 0.10

    return clamp_score(score)
