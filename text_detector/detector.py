from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ScamPattern:
    keyword: str
    weight: float
    category: str


PATTERNS = [
    ScamPattern("Polizei", 0.20, "Identitätsvortäuschung"),
    ScamPattern("Bundespolizei", 0.22, "Identitätsvortäuschung"),
    ScamPattern("Europol", 0.20, "Identitätsvortäuschung"),
    ScamPattern("Staatsanwaltschaft", 0.22, "Identitätsvortäuschung"),
    ScamPattern("Gericht", 0.16, "Identitätsvortäuschung"),
    ScamPattern("Finanzamt", 0.16, "Identitätsvortäuschung"),
    ScamPattern("Bankmitarbeiter", 0.14, "Identitätsvortäuschung"),
    ScamPattern("Kundenservice", 0.08, "Identitätsvortäuschung"),
    ScamPattern("Geldwäsche", 0.30, "Drohung"),
    ScamPattern("Straftat", 0.24, "Drohung"),
    ScamPattern("Haftbefehl", 0.30, "Drohung"),
    ScamPattern("Konto gesperrt", 0.25, "Drohung"),
    ScamPattern("Konto eingefroren", 0.25, "Drohung"),
    ScamPattern("Strafverfahren", 0.24, "Drohung"),
    ScamPattern("Sicherheitskonto", 0.35, "Geldtransfer"),
    ScamPattern("überweisen", 0.25, "Geldtransfer"),
    ScamPattern("Überweisung", 0.22, "Geldtransfer"),
    ScamPattern("Kaution", 0.20, "Geldtransfer"),
    ScamPattern("Gebühr", 0.14, "Geldtransfer"),
    ScamPattern("Guthabenkarte", 0.22, "Geldtransfer"),
    ScamPattern("TAN", 0.28, "Zugangsdaten"),
    ScamPattern("PIN", 0.20, "Zugangsdaten"),
    ScamPattern("Passwort", 0.18, "Zugangsdaten"),
    ScamPattern("Zugangsdaten", 0.22, "Zugangsdaten"),
    ScamPattern("Online-Banking", 0.16, "Zugangsdaten"),
    ScamPattern("Bildschirm teilen", 0.28, "Fernzugriff"),
    ScamPattern("AnyDesk", 0.26, "Fernzugriff"),
    ScamPattern("TeamViewer", 0.26, "Fernzugriff"),
    ScamPattern("Fernwartung", 0.24, "Fernzugriff"),
    ScamPattern("niemandem erzählen", 0.26, "Isolation"),
    ScamPattern("nicht mit Ihrer Familie sprechen", 0.24, "Isolation"),
    ScamPattern("vertraulich", 0.12, "Isolation"),
    ScamPattern("sofort", 0.12, "Dringlichkeit"),
    ScamPattern("dringend", 0.12, "Dringlichkeit"),
    ScamPattern("innerhalb von", 0.10, "Dringlichkeit"),
]

COMBINATION_BONUSES = {
    frozenset({"Identitätsvortäuschung", "Geldtransfer"}): 0.18,
    frozenset({"Identitätsvortäuschung", "Drohung"}): 0.18,
    frozenset({"Geldtransfer", "Isolation"}): 0.16,
    frozenset({"Zugangsdaten", "Fernzugriff"}): 0.18,
    frozenset({"Drohung", "Dringlichkeit"}): 0.12,
}


def detect_text_scam(text: str) -> dict[str, Any]:
    normalized_text = _normalize_text(text)
    matches = _match_patterns(normalized_text)
    categories = sorted({pattern.category for pattern in matches})

    base_score = sum(pattern.weight for pattern in matches)
    bonus_score = _combination_bonus(set(categories))
    length_adjustment = _length_adjustment(normalized_text, matches)
    risk = _clamp(base_score + bonus_score + length_adjustment)

    return {
        "risk": round(risk, 4),
        "confidence": _confidence(normalized_text, matches),
        "keywords": [pattern.keyword for pattern in matches],
        "categories": categories,
        "evidence": _evidence(matches, categories, bonus_score),
        "embedding": [],
    }


def _normalize_text(text: str) -> str:
    return "".join(str(text).split()).lower()


def _match_patterns(text: str) -> list[ScamPattern]:
    seen: set[str] = set()
    matches: list[ScamPattern] = []

    for pattern in PATTERNS:
        if pattern.keyword.lower() in text and pattern.keyword not in seen:
            matches.append(pattern)
            seen.add(pattern.keyword)

    return matches


def _combination_bonus(categories: set[str]) -> float:
    bonus = 0.0
    for required_categories, value in COMBINATION_BONUSES.items():
        if required_categories.issubset(categories):
            bonus += value
    return bonus


def _length_adjustment(text: str, matches: list[ScamPattern]) -> float:
    if not matches:
        return 0.0
    if len(text) < 20:
        return -0.05
    if len(text) > 120:
        return 0.05
    return 0.0


def _confidence(text: str, matches: list[ScamPattern]) -> float:
    if not text:
        return 0.0

    confidence = 0.45 + min(len(matches) * 0.08, 0.40)
    if len(text) > 40:
        confidence += 0.10
    return round(_clamp(confidence), 4)


def _evidence(matches: list[ScamPattern], categories: list[str], bonus_score: float) -> list[str]:
    evidence: list[str] = []

    if matches:
        evidence.append("Risikobegriffe erkannt: " + ", ".join(pattern.keyword for pattern in matches))

    if "Identitätsvortäuschung" in categories:
        evidence.append("Hinweis auf vorgetäuschte Behörden- oder Unternehmensidentität")

    if "Geldtransfer" in categories:
        evidence.append("Hinweis auf Überweisung, Kaution oder Geldtransfer")

    if "Zugangsdaten" in categories:
        evidence.append("Hinweis auf Abfrage von TAN, PIN, Passwort oder Zugangsdaten")

    if "Fernzugriff" in categories:
        evidence.append("Hinweis auf Fernzugriff oder Bildschirmfreigabe")

    if "Isolation" in categories:
        evidence.append("Hinweis auf Geheimhaltung oder Isolation von Angehörigen")

    if bonus_score > 0:
        evidence.append("Mehrere Hochrisiko-Muster treten gemeinsam auf")

    return evidence


def _clamp(value: float) -> float:
    return max(0.0, min(float(value), 1.0))
