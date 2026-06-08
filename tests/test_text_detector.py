import unittest

from text_detector import detect_text_scam


class TextDetectorTest(unittest.TestCase):
    def test_detects_high_risk_impersonation_transfer_script(self):
        result = detect_text_scam(
            "Hier spricht die Polizei. Ihr Konto steht im Verdacht der Geldwäsche. "
            "Erzählen Sie niemandem davon und überweisen Sie das Geld auf ein Sicherheitskonto."
        )

        self.assertGreaterEqual(result["risk"], 0.85)
        self.assertIn("Polizei", result["keywords"])
        self.assertIn("Geldwäsche", result["keywords"])
        self.assertIn("Sicherheitskonto", result["keywords"])
        self.assertIn("Identitätsvortäuschung", result["categories"])
        self.assertIn("Geldtransfer", result["categories"])

    def test_detects_credential_and_remote_control_risk(self):
        result = detect_text_scam("Öffnen Sie AnyDesk, teilen Sie Ihren Bildschirm und nennen Sie mir die TAN.")

        self.assertGreaterEqual(result["risk"], 0.60)
        self.assertIn("TAN", result["keywords"])
        self.assertIn("AnyDesk", result["keywords"])
        self.assertIn("Fernzugriff", result["categories"])

    def test_benign_text_stays_low(self):
        result = detect_text_scam("Guten Tag, Ihr Paket wurde beim Nachbarn abgegeben.")

        self.assertEqual(result["risk"], 0.0)
        self.assertEqual(result["keywords"], [])
        self.assertEqual(result["evidence"], [])


if __name__ == "__main__":
    unittest.main()
