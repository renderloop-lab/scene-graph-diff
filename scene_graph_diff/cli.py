"""CLI entrypoint for scene-graph-diff."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .differ import diff_scene_graphs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="scene-graph-diff",
        description="Compute deterministic scene-graph diffs and enforce unmodified-shot guards.",
    )
    parser.add_argument("before", type=Path, help="Baseline scene graph JSON file.")
    parser.add_argument("after", type=Path, help="Candidate scene graph JSON file.")
    parser.add_argument(
        "--allowed-shots",
        nargs="*",
        default=None,
        help="Shot IDs permitted to change; any other modified shot triggers failure.",
    )
    parser.add_argument(
        "--max-camera-drift-mm",
        type=float,
        default=None,
        help="Optional ceiling on camera rig positional drift in millimeters.",
    )
    args = parser.parse_args(argv)

    before = json.loads(args.before.read_text(encoding="utf-8"))
    after = json.loads(args.after.read_text(encoding="utf-8"))
    allowed = set(args.allowed_shots) if args.allowed_shots is not None else None

    result = diff_scene_graphs(
        before,
        after,
        allowed_shots=allowed,
        max_camera_drift_mm=args.max_camera_drift_mm,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
