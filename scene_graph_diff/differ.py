"""Compare two declarative scene-graph JSON manifests and enforce shot-level invariants."""

from __future__ import annotations

import math
from typing import Any


def _vec3_distance_mm(a: list[float] | None, b: list[float] | None) -> float:
    if not a or not b or len(a) != 3 or len(b) != 3:
        return 0.0
    dx = float(a[0]) - float(b[0])
    dy = float(a[1]) - float(b[1])
    dz = float(a[2]) - float(b[2])
    # Scene units assumed in meters; report millimeter drift.
    return round(math.sqrt(dx * dx + dy * dy + dz * dz) * 1000.0, 3)


def diff_scene_graphs(
    before: dict[str, Any],
    after: dict[str, Any],
    allowed_shots: set[str] | None = None,
    max_camera_drift_mm: float | None = None,
) -> dict[str, Any]:
    """Compute shot-level structural differences and flag unintended mutations."""
    before_shots = {s["id"]: s for s in before.get("shots", [])}
    after_shots = {s["id"]: s for s in after.get("shots", [])}
    all_ids = sorted(set(before_shots.keys()) | set(after_shots.keys()))

    modified_shots: list[str] = []
    unintended_mutations: list[dict[str, Any]] = []
    shot_deltas: list[dict[str, Any]] = []
    max_observed_drift = 0.0

    for sid in all_ids:
        b = before_shots.get(sid)
        a = after_shots.get(sid)
        if b == a:
            continue

        modified_shots.append(sid)
        if b is None:
            delta: dict[str, Any] = {"shot_id": sid, "change": "added"}
        elif a is None:
            delta = {"shot_id": sid, "change": "removed"}
        else:
            b_cam = b.get("camera", {})
            a_cam = a.get("camera", {})
            drift_mm = _vec3_distance_mm(b_cam.get("position"), a_cam.get("position"))
            max_observed_drift = max(max_observed_drift, drift_mm)
            changed_keys = sorted(
                k for k in (set(b.keys()) | set(a.keys())) if b.get(k) != a.get(k)
            )
            delta = {
                "shot_id": sid,
                "change": "modified",
                "changed_fields": changed_keys,
                "camera_rig_drift_mm": drift_mm,
                "frame_delta": int(a.get("frames", 0)) - int(b.get("frames", 0)),
            }

        shot_deltas.append(delta)
        if allowed_shots is not None and sid not in allowed_shots:
            unintended_mutations.append(delta)

    drift_exceeded = (
        max_camera_drift_mm is not None and max_observed_drift > max_camera_drift_mm
    )
    passed = len(unintended_mutations) == 0 and not drift_exceeded

    return {
        "stage": "02_code_synthesis",
        "modified_shots": modified_shots,
        "unintended_shot_mutations": len(unintended_mutations),
        "unintended_details": unintended_mutations,
        "max_camera_rig_drift_mm": max_observed_drift,
        "shot_deltas": shot_deltas,
        "status": "BUILD_CLEAN" if passed else "REGRESSION_DETECTED",
        "passed": passed,
    }
