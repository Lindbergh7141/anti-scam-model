import json
import sys
from pathlib import Path

from fusion import fuse_risk


def main() -> int:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("examples/sample_input.json")
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    result = fuse_risk(payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
