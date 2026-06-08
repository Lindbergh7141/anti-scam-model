import unittest

from fusion import fuse_risk
from fusion.metadata import compute_metadata_risk
from fusion.schema import MetadataResult


class FusionTest(unittest.TestCase):
    def test_metadata_risk_uses_call_context(self):
        metadata = MetadataResult(
            unknown_number=True,
            country_mismatch=True,
            night_call=False,
            call_duration=38,
        )

        self.assertEqual(compute_metadata_risk(metadata), 0.55)

    def test_fusion_promotes_high_risk_text_keywords_to_critical(self):
        result = fuse_risk(
            {
                "call_id": "call_001",
                "text_result": {
                    "risk": 0.82,
                    "confidence": 0.9,
                    "keywords": ["Polizei", "Geldwäsche", "Sicherheitskonto"],
                    "embedding": [],
                },
                "audio_result": {
                    "risk": 0.65,
                    "confidence": 0.75,
                    "speech_rate": 1.4,
                    "pitch_variance": 0.72,
                    "pause_ratio": 0.12,
                },
                "metadata_result": {
                    "unknown_number": True,
                    "country_mismatch": True,
                    "night_call": False,
                    "call_duration": 38,
                },
            }
        )

        self.assertGreaterEqual(result["final_risk"], 0.85)
        self.assertEqual(result["risk_level"], "critical")
        self.assertEqual(result["signals"], {"text": 0.82, "audio": 0.65, "metadata": 0.55})
        self.assertIn("Textrisiko-Begriffe erkannt: Polizei, Geldwäsche, Sicherheitskonto", result["evidence"])

    def test_low_risk_call_stays_low(self):
        result = fuse_risk(
            {
                "call_id": "call_002",
                "text_result": {"risk": 0.1, "keywords": []},
                "audio_result": {"risk": 0.2},
                "metadata_result": {
                    "unknown_number": False,
                    "country_mismatch": False,
                    "night_call": False,
                    "call_duration": 45,
                },
            }
        )

        self.assertEqual(result["final_risk"], 0.11)
        self.assertEqual(result["risk_level"], "low")
        self.assertEqual(result["evidence"], [])


if __name__ == "__main__":
    unittest.main()
