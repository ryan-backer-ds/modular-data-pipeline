"""Runtime context for pipeline execution."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class PipelineContext:
    """Holds runtime metadata for a single pipeline run.

    Attributes:
        run_id: Unique identifier for this pipeline execution.
        started_at: Timestamp when the pipeline run started.
        config: Arbitrary configuration dictionary.
        metadata: Mutable dict for storing run-time state.
    """

    run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    started_at: datetime = field(default_factory=datetime.utcnow)
    config: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def raw_dir(self) -> Path:
        """Path to the raw data directory."""
        return Path(self.config.get("raw_dir", "data/raw"))

    @property
    def staging_dir(self) -> Path:
        """Path to the staging data directory."""
        return Path(self.config.get("staging_dir", "data/staging"))

    @property
    def processed_dir(self) -> Path:
        """Path to the processed data directory."""
        return Path(self.config.get("processed_dir", "data/processed"))

    def record(self, key: str, value: Any) -> None:
        """Store a value in the metadata dict.

        Args:
            key: Metadata key.
            value: Value to store.
        """
        self.metadata[key] = value
