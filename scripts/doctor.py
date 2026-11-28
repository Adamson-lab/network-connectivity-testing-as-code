import json
from pathlib import Path
import sys


def run_doctor(root: Path) -> int:
    failures: list[str] = []
    cfg_path = root / "config" / "connectivity_defaults.json"
    schema_path = root / "schema" / "connectivity_test.schema.json"
    suites_dir = root / "test-suites"

    if not cfg_path.exists():
        failures.append("x missing config/connectivity_defaults.json")
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if "aws-reachability" not in cfg.get("allowed_providers", []):
                failures.append("x aws-reachability missing in allowed_providers")
        except Exception as exc:
            failures.append(f"x invalid json in config/connectivity_defaults.json: {exc}")

    if not schema_path.exists():
        failures.append("x missing schema/connectivity_test.schema.json")
    else:
        try:
            json.loads(schema_path.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"x invalid json in schema/connectivity_test.schema.json: {exc}")

    suite_files = sorted(suites_dir.glob("*.yaml")) if suites_dir.exists() else []
    if not suite_files:
        failures.append("x no YAML files found in test-suites/")

    if failures:
        for f in failures:
            print(f)
        return 1

    print(f"ok connectivity config, schema, and {len(suite_files)} test suite YAML files verified")
    return 0


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    sys.exit(run_doctor(repo_root))
