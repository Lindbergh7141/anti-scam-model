# Anti-Scam Multimodal Fusion

This project starts with a minimal multimodal fusion plugin for phone-scam risk scoring.

Input modalities:

- Whisper/text classifier result
- Audio feature/model result
- Call metadata

Run the sample:

```bash
python3 run_fusion.py examples/sample_input.json
```

Run the text scam detector:

```bash
python3 run_text_detector.py examples/sample_transcript.txt
```

Run tests:

```bash
python3 -m unittest discover -s tests
```

Expected output:

- `final_risk`: fused scam risk score from 0 to 1
- `risk_level`: `low`, `medium`, `high`, or `critical`
- `signals`: per-modality risk signals
- `evidence`: human-readable risk reasons
