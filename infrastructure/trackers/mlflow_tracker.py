from dataclasses import dataclass
from typing import Any, Optional

from mlflow.exceptions import RestException
from mlflow.tracking import MlflowClient

from infrastructure.experiment_tracker import Tracker, TrackerConfig


@dataclass
class MLFlowTrackerConfig(TrackerConfig):
    """
    Configuration for the MLFlowTracker.

    Attributes:
        tracking_uri (str): URI for the MLFlow tracking server.
        registry_uri (str): URI for the MLFlow model registry.
    """

    tracking_uri: str
    registry_uri: str


class MLFlowTracker(Tracker):
    """
    An implementation of the Tracker interface for MLFlow.

    This class interacts with the MLFlow tracking backend to manage experiments, runs,
    and log metrics, parameters, and artifacts.
    """

    resource_config = MLFlowTrackerConfig

    def __init__(self, config: Optional[TrackerConfig] = None):
        """
        Initialize the MLFlow tracker with the given configuration.

        Args:
            config (TrackerConfig, optional): Configuration containing MLFlow settings.
        """
        self.config = config or MLFlowTrackerConfig.from_env()
        self.client = MlflowClient(
            tracking_uri=self.config.tracking_uri, registry_uri=self.config.registry_uri
        )

    def create_experiment(self, experiment_name: str, description: str = None) -> str:
        """
        Create a new experiment in MLFlow or retrieve the existing one.

        Args:
            experiment_name (str): Name of the experiment.
            description (str, optional): Description of the experiment.

        Returns:
            str: The experiment ID.
        """
        try:
            experiment_id = self.client.create_experiment(experiment_name)
        except RestException:
            experiment = self.client.get_experiment_by_name(experiment_name)
            if experiment:
                experiment_id = experiment.experiment_id
            else:
                raise
        return experiment_id

    def start_run(self, experiment_id: str, run_name: str, tags: dict = None) -> str:
        """
        Start a new run within the specified experiment.

        Args:
            experiment_id (str): ID of the experiment to associate with the run.
            run_name (str): Name of the run.
            tags (dict, optional): Tags to associate with the run.

        Returns:
            str: The run ID.
        """
        if not experiment_id:
            raise ValueError("Experiment ID is required to start a run.")

        active_run = self.client.create_run(
            experiment_id=experiment_id, run_name=run_name
        )
        if tags:
            self.client.set_tags(active_run.info.run_id, tags)
        return active_run.info.run_id

    def log_metric(self, run_id: str, name: str, value: float, step: int = None):
        """
        Log a single metric to the specified run.

        Args:
            run_id (str): ID of the run to log the metric to.
            name (str): Name of the metric.
            value (float): Value of the metric.
            step (int, optional): Step number for the metric.

        Raises:
            ValueError: If the run ID is not provided.
        """
        if not run_id:
            raise ValueError("Run ID is required to log a metric.")
        self.client.log_metric(run_id, name, value, step=step)

    def log_metrics(self, run_id: str, metrics: dict, step: int = None):
        """
        Log multiple metrics to the specified run.

        Args:
            run_id (str): ID of the run to log the metrics to.
            metrics (dict): A dictionary of metric names and values.
            step (int, optional): Step number for the metrics.

        Raises:
            ValueError: If the run ID is not provided.
        """
        for name, value in metrics.items():
            self.log_metric(run_id, name, value, step)

    def log_parameter(self, run_id: str, name: str, value: Any):
        """
        Log a single parameter to the specified run.

        Args:
            run_id (str): ID of the run to log the parameter to.
            name (str): Name of the parameter.
            value (Any): Value of the parameter.

        Raises:
            ValueError: If the run ID is not provided.
        """
        if not run_id:
            raise ValueError("Run ID is required to log a parameter.")
        self.client.log_param(run_id, name, value)

    def log_parameters(self, run_id: str, parameters: dict):
        """
        Log multiple parameters to the specified run.

        Args:
            run_id (str): ID of the run to log the parameters to.
            parameters (dict): A dictionary of parameter names and values.

        Raises:
            ValueError: If the run ID is not provided.
        """
        for name, value in parameters.items():
            self.log_parameter(run_id, name, value)

    def log_artifact(self, run_id: str, artifact: Any):
        """
        Log an artifact to the specified run.

        Args:
            run_id (str): ID of the run to log the artifact to.
            artifact (Any): Path to the artifact to be logged.

        Raises:
            ValueError: If the run ID is not provided.
        """
        if not run_id:
            raise ValueError("Run ID is required to log an artifact.")
        self.client.log_artifact(run_id, artifact)
