"""Unit tests for scene-graph-diff."""

from __future__ import annotations

import unittest

from scene_graph_diff.differ import diff_scene_graphs


class SceneGraphDiffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.baseline = {
            "fps": 24,
            "shots": [
                {
                    "id": "shot_01",
                    "frames": 48,
                    "camera": {"position": [0.0, -5.0, 1.6], "fov_deg": 35.0},
                },
                {
                    "id": "shot_02",
                    "frames": 72,
                    "camera": {"position": [1.2, -3.5, 1.4], "fov_deg": 50.0},
                },
            ],
        }

    def test_allowed_shot_edit_passes(self) -> None:
        after = {
            "fps": 24,
            "shots": [
                self.baseline["shots"][0],
                {
                    "id": "shot_02",
                    "frames": 72,
                    "camera": {"position": [1.2, -3.5, 1.4], "fov_deg": 48.0},
                },
            ],
        }
        res = diff_scene_graphs(self.baseline, after, allowed_shots={"shot_02"})
        self.assertTrue(res["passed"])
        self.assertEqual(res["modified_shots"], ["shot_02"])
        self.assertEqual(res["unintended_shot_mutations"], 0)

    def test_unintended_shot_mutation_fails(self) -> None:
        after = {
            "fps": 24,
            "shots": [
                {
                    "id": "shot_01",
                    "frames": 48,
                    "camera": {"position": [0.05, -5.0, 1.6], "fov_deg": 35.0},
                },
                self.baseline["shots"][1],
            ],
        }
        res = diff_scene_graphs(self.baseline, after, allowed_shots={"shot_02"})
        self.assertFalse(res["passed"])
        self.assertEqual(res["unintended_shot_mutations"], 1)
        self.assertEqual(res["max_camera_rig_drift_mm"], 50.0)


if __name__ == "__main__":
    unittest.main()
