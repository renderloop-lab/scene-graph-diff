# scene-graph-diff

Structural diffing and cross-shot regression guards for declarative 3D scene graphs and timeline manifests.

Part of [RenderLoop Lab](https://renderloop-lab.github.io/).

## Why It Exists

When autonomous coding agents patch a localized defect in shot `N`, they frequently introduce unintended camera-rig drift, shader edits, or frame-count regressions in untouched shots. `scene-graph-diff` compares declarative JSON scene manifests before and after an agent iteration and exits non-zero whenever an out-of-scope shot mutates or camera drift exceeds threshold.

## Usage

```bash
# Run unit tests
python -m unittest discover -s tests -v

# Enforce shot-level invariance during a targeted repair loop
python -m scene_graph_diff.cli before.scene.json after.scene.json \
  --allowed-shots shot_04 \
  --max-camera-drift-mm 0.5
```

## License

MIT
