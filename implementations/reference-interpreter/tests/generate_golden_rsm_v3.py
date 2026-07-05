"""Snapshot conformance/spec-tests/rsm into immutable golden-rsm-v3 corpus."""

from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path

from vde.models.ir_manifest import RSM_STAGE_VERSION

REPO_ROOT = Path(__file__).resolve().parents[3]
SOURCE = REPO_ROOT / "conformance" / "spec-tests" / "rsm"
TARGET = REPO_ROOT / "conformance" / "golden-rsm-v3" / "cases"


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Missing source corpus: {SOURCE}")

    if TARGET.exists():
        shutil.rmtree(TARGET)
    shutil.copytree(SOURCE, TARGET)

    case_ids: list[str] = []
    for manifest_path in sorted(TARGET.rglob("manifest.json")):
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("status") != "deferred":
            case_ids.append(manifest.get("id", str(manifest_path.parent.relative_to(TARGET))))

    freeze_manifest = {
        "corpus_id": "golden-rsm-v3",
        "frozen_at": date.today().isoformat(),
        "stage_version": RSM_STAGE_VERSION,
        "source": "conformance/spec-tests/rsm/",
        "case_count": len(case_ids),
        "cases": case_ids,
        "tag": "reference-interpreter-stage3-rsm-frozen",
        "immutable": True,
    }
    (REPO_ROOT / "conformance" / "golden-rsm-v3" / "manifest.json").write_text(
        json.dumps(freeze_manifest, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote golden-rsm-v3 with {len(case_ids)} cases at stage {RSM_STAGE_VERSION}")


if __name__ == "__main__":
    main()
