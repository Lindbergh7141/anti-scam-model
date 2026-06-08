import json
import sys
from pathlib import Path

from text_detector import detect_text_scam


def main() -> int:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("examples/sample_transcript.txt")
    text = input_path.read_text(encoding="utf-8")
    result = detect_text_scam(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
