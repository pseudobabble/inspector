# inspector

`inspector` is a prototype for configurable MLOps pipelines.

The recovery target is intentionally narrower than the current repo:

```text
Dagster YAML config -> train model -> export ONNX -> save artifact -> generic ONNX prediction service
```

The project currently contains a few strands of prototype work:

- `infrastructure/`: reusable MLOps service abstractions.
- `training-ucd/`: Dagster user-code deployment for training jobs.
- `predict-ucd/`: early prediction user-code deployment.
- `webapp/`: document upload/search API experiment. This is not part of the recovery critical path.
- `dagster-docker/`, `mlflow/`, `docker-compose.yml`: orchestration and local service experiments.
- `docs/recovery-plan.md`: the current plan for making the repo workable again.

## Current Focus

Build one local vertical slice before broadening the platform:

1. Load the diabetes CSV from config.
2. Preprocess it for a regression task.
3. Train a scikit-learn linear regression model.
4. Evaluate it with basic regression metrics.
5. Export the model to ONNX.
6. Save the model and metadata to a local artifact store.
7. Load the ONNX model through a generic inference path and predict one sample.

See [docs/recovery-plan.md](docs/recovery-plan.md) for the detailed recovery plan.
