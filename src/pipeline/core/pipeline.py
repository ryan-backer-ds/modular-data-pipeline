"""Pipeline orchestrator — chains Extract → Transform → Load steps."""

import logging
import time
from typing import Any

import pandas as pd

from pipeline.core.context import PipelineContext
from pipeline.core.exceptions import PipelineError
from pipeline.extractors.base import BaseExtractor
from pipeline.loaders.base import BaseLoader
from pipeline.transformers.base import BaseTransformer

logger = logging.getLogger(__name__)


class Pipeline:
    """Orchestrates a sequence of extract, transform, and load steps.

    The Pipeline wires together one extractor, zero-or-more transformers,
    and one loader.  Each step is called in order; a failed step raises
    PipelineError and halts execution.

    Args:
        extractor: Component responsible for reading raw data.
        transformers: Ordered list of transformation steps.
        loader: Component responsible for persisting processed data.
        context: Runtime context shared across all steps.
    """

    def __init__(
        self,
        extractor: BaseExtractor,
        transformers: list[BaseTransformer],
        loader: BaseLoader,
        context: PipelineContext | None = None,
    ) -> None:
        self.extractor = extractor
        self.transformers = transformers
        self.loader = loader
        self.context = context or PipelineContext()

    def run(self) -> dict[str, Any]:
        """Execute the full ETL pipeline.

        Returns:
            A summary dict with run_id, row counts, timing, and status.

        Raises:
            PipelineError: On any unrecoverable step failure.
        """
        run_id = self.context.run_id
        logger.info("Pipeline run started", extra={"run_id": run_id})
        wall_start = time.perf_counter()
        summary: dict[str, Any] = {"run_id": run_id, "status": "failed"}

        try:
            # --- Extract ---
            t0 = time.perf_counter()
            df = self.extractor.extract()
            extract_s = time.perf_counter() - t0
            logger.info(
                f"Extracted {len(df):,} rows in {extract_s:.2f}s",
                extra={"run_id": run_id, "rows": len(df)},
            )
            summary["rows_extracted"] = len(df)

            # --- Transform ---
            for transformer in self.transformers:
                name = type(transformer).__name__
                t0 = time.perf_counter()
                df = transformer.transform(df)
                elapsed = time.perf_counter() - t0
                logger.info(
                    f"{name}: {len(df):,} rows in {elapsed:.2f}s",
                    extra={"run_id": run_id, "transformer": name, "rows": len(df)},
                )
            summary["rows_transformed"] = len(df)

            # --- Load ---
            t0 = time.perf_counter()
            rows_loaded = self.loader.load(df)
            load_s = time.perf_counter() - t0
            logger.info(
                f"Loaded {rows_loaded:,} rows in {load_s:.2f}s",
                extra={"run_id": run_id, "rows_loaded": rows_loaded},
            )
            summary["rows_loaded"] = rows_loaded

            total_s = time.perf_counter() - wall_start
            summary["elapsed_seconds"] = round(total_s, 3)
            summary["status"] = "success"
            logger.info(
                f"Pipeline complete in {total_s:.2f}s",
                extra={"run_id": run_id, "summary": summary},
            )

        except Exception as exc:
            summary["error"] = str(exc)
            logger.exception(
                f"Pipeline failed: {exc}", extra={"run_id": run_id}
            )
            raise PipelineError(str(exc)) from exc

        return summary
