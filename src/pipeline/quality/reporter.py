"""Quality report generator — aggregates check results into a JSON report."""

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline.utils.file_io import ensure_dir, write_json

logger = logging.getLogger(__name__)


class QualityReporter:
    """Collects quality check results and writes a JSON report.

    Args:
        output_dir: Directory where the report file will be written.
        run_id: Pipeline run identifier included in the report.
    """

    def __init__(self, output_dir: str | Path, run_id: str = "unknown") -> None:
        self.output_dir = Path(output_dir)
        self.run_id = run_id
        self._sections: dict[str, list[dict[str, Any]]] = {}

    def add_section(self, name: str, checks: list[dict[str, Any]]) -> None:
        """Add a named group of check results to the report.

        Args:
            name: Section label (e.g. "orders", "customers").
            checks: List of check result dicts from quality.checks.
        """
        self._sections[name] = checks

    def summary(self) -> dict[str, Any]:
        """Compute aggregate pass/fail counts across all sections.

        Returns:
            Dict with total_checks, passed, failed, and pass_rate.
        """
        all_checks = [c for checks in self._sections.values() for c in checks]
        total = len(all_checks)
        passed = sum(1 for c in all_checks if c.get("status") == "pass")
        failed = sum(1 for c in all_checks if c.get("status") == "fail")
        return {
            "total_checks": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": round(passed / total, 4) if total else 1.0,
        }

    def generate(self) -> dict[str, Any]:
        """Build and return the full report dict.

        Returns:
            Complete quality report as a nested dict.
        """
        report = {
            "run_id": self.run_id,
            "generated_at": datetime.now(tz=timezone.utc).isoformat(),
            "summary": self.summary(),
            "sections": self._sections,
        }
        return report

    def write(self, filename: str | None = None) -> Path:
        """Generate the report and write it to disk as JSON.

        Args:
            filename: Override the default filename. Defaults to
                      ``quality_report_{run_id}.json``.

        Returns:
            Path to the written report file.
        """
        ensure_dir(self.output_dir)
        fname = filename or f"quality_report_{self.run_id}.json"
        path = self.output_dir / fname
        report = self.generate()
        write_json(report, path)

        summary = report["summary"]
        logger.info(
            f"Quality report written: {path} "
            f"({summary['passed']}/{summary['total_checks']} checks passed)",
            extra={"report_path": str(path), "summary": summary},
        )
        return path
