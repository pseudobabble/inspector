import redis


class RedisStateStore:
    def __init__(self, redis_host="localhost", redis_port=6379, namespace="inspector"):
        """
        Initialize the RedisStateStore.

        Args:
            redis_host (str): Redis server hostname.
            redis_port (int): Redis server port.
            namespace (str): Namespace for keys to avoid collisions.
        """
        self.redis = redis.Redis(host=redis_host, port=redis_port)
        self.namespace = namespace

    def _key(
        self, key_type: str, name: str, user_id: str = "", pipeline_id: str = ""
    ) -> str:
        """
        Generate a namespaced Redis key.

        Args:
            key_type (str): Type of the key (e.g., 'experiment' or 'run').
            name (str): Name of the experiment or run.
            user_id (str): Optional user ID to further namespace the key.
            pipeline_id (str): Optional pipeline ID to further namespace the key.

        Returns:
            str: Fully namespaced key.
        """
        parts = [self.namespace, user_id, pipeline_id, key_type, name]
        return ":".join(filter(None, parts))

    def save_experiment_id(
        self,
        experiment_name: str,
        experiment_id: str,
        user_id: str = "",
        pipeline_id: str = "",
    ):
        """
        Save the experiment ID to Redis.

        Args:
            experiment_name (str): Name of the experiment.
            experiment_id (str): ID of the experiment.
            user_id (str): Optional user ID.
            pipeline_id (str): Optional pipeline ID.
        """
        key = self._key("experiment", experiment_name, user_id, pipeline_id)
        self.redis.set(key, experiment_id)

    def get_experiment_id(
        self, experiment_name: str, user_id: str = "", pipeline_id: str = ""
    ) -> str:
        """
        Retrieve the experiment ID from Redis.

        Args:
            experiment_name (str): Name of the experiment.
            user_id (str): Optional user ID.
            pipeline_id (str): Optional pipeline ID.

        Returns:
            str: The experiment ID, or None if not found.
        """
        key = self._key("experiment", experiment_name, user_id, pipeline_id)
        experiment_id = self.redis.get(key)
        return experiment_id.decode() if experiment_id else None

    def save_run_id(
        self, run_name: str, run_id: str, user_id: str = "", pipeline_id: str = ""
    ):
        """
        Save the run ID to Redis.

        Args:
            run_name (str): Name of the run.
            run_id (str): ID of the run.
            user_id (str): Optional user ID.
            pipeline_id (str): Optional pipeline ID.
        """
        key = self._key("run", run_name, user_id, pipeline_id)
        self.redis.set(key, run_id)

    def get_run_id(
        self, run_name: str, user_id: str = "", pipeline_id: str = ""
    ) -> str:
        """
        Retrieve the run ID from Redis.

        Args:
            run_name (str): Name of the run.
            user_id (str): Optional user ID.
            pipeline_id (str): Optional pipeline ID.

        Returns:
            str: The run ID, or None if not found.
        """
        key = self._key("run", run_name, user_id, pipeline_id)
        run_id = self.redis.get(key)
        return run_id.decode() if run_id else None
