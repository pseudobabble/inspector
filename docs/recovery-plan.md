# Recovery Plan

This repo is salvageable, but the recovery path is to shrink the surface area
until the core MLOps loop works again.

## Goal

Make this flow work end to end:

```text
Dagster YAML config -> train model -> export ONNX -> save artifact -> generic ONNX prediction service
```

The user-facing idea is that a Dagster run config can select pipeline
components dynamically:

- data source
- preprocessor
- estimator/model
- evaluator
- artifact store
- ONNX exporter

The implementation should stay deliberately boring until the vertical slice is
working. Prefer explicit registries over plugin systems or dynamic imports.

## Keep In The Critical Path

- `infrastructure/`: shared interfaces, component registries, and local
  implementations.
- `training-ucd/`: the Dagster training job that wires the selected components
  together.
- a new `onnx-inference/` or `inference/` service: a generic ONNX Runtime
  prediction service.
- `diabetes.csv`: the initial example dataset.
- local filesystem artifacts first, then S3/MinIO.

## Park For Later

- `webapp/`: document upload, semantic search, and webhook experiments.
- Tika/OCR/document conversion.
- MLflow tracking.
- Jupyter/dagstermill ideas.
- multi-model serving policies.
- user interface work.

These can come back once the train/export/predict loop is stable.

## Target Shape

The core package should expose a small set of component contracts:

```text
DataSource.load() -> raw dataset
Preprocessor.transform(raw dataset) -> train/eval split
Estimator.train(train/eval split) -> trained model
Evaluator.evaluate(trained model, train/eval split) -> metrics
OnnxExporter.export(trained model, sample input) -> ONNX artifact
ArtifactStore.put/get(...) -> stored artifact and metadata
```

Use plain registries for selection:

```python
DATA_SOURCES = {
    "local_csv": LocalCsvDataSource,
}

PREPROCESSORS = {
    "diabetes_regression": DiabetesRegressionPreprocessor,
}

ESTIMATORS = {
    "sklearn_linear_regression": SklearnLinearRegressionEstimator,
}
```

Dagster resources should read a `type` key from config, look up the class, and
pass the remaining config through to that component.

## First Milestone

Train and serve one model locally without Docker, MLflow, or S3:

1. `training-ucd` loads `diabetes.csv` through a `local_csv` data source.
2. The preprocessor builds a train/eval split for `bmi -> target` regression.
3. The estimator trains `sklearn.linear_model.LinearRegression`.
4. The evaluator writes basic regression metrics.
5. The exporter writes an ONNX model under `artifacts/models/`.
6. Model metadata is written next to the ONNX artifact.
7. A local inference script or service loads the ONNX model and predicts one
   sample.

The first run config should look roughly like this:

```yaml
resources:
  data_source:
    config:
      type: local_csv
      path: diabetes.csv

  preprocessor:
    config:
      type: diabetes_regression
      feature_column: bmi
      target_column: target
      evaluation_fraction: 0.3

  estimator:
    config:
      type: sklearn_linear_regression

  evaluator:
    config:
      type: regression

  artifact_store:
    config:
      type: local
      root: artifacts/models

ops:
  save_model:
    config:
      model_name: diabetes-linear-regression
```

## Follow-On Milestones

After the local slice works:

1. Add MinIO/S3 implementations for data and artifact storage.
2. Reintroduce MLflow for experiment and metric tracking.
3. Replace the old `predict-ucd` deployment with a generic ONNX inference
   service.
4. Add more preprocessors and estimators through the registry pattern.
5. Bring the document-processing app back as a use case, not as part of the
   platform core.

## Working Rules

- Do not generalize a second implementation until the first vertical slice runs.
- Keep config schemas explicit and readable in Dagster YAML.
- Keep inference independent of training frameworks. It should load ONNX and
  metadata only.
- Prefer local development commands before Docker composition.
- Keep generated artifacts out of git.
