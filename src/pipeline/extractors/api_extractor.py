"""REST API extractor with pagination support."""

import logging
from typing import Any

import pandas as pd
import requests

from pipeline.core.exceptions import ExtractionError
from pipeline.extractors.base import BaseExtractor

logger = logging.getLogger(__name__)


class ApiExtractor(BaseExtractor):
    """Fetches records from a paginated REST API endpoint.

    Args:
        url: Base URL of the API endpoint.
        headers: HTTP headers to include in each request.
        params: Query parameters for the initial request.
        records_key: JSON key that contains the list of records.
        session: Optional pre-configured requests.Session.
    """

    def __init__(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        records_key: str = "data",
        session: requests.Session | None = None,
    ) -> None:
        self.url = url
        self.headers = headers or {}
        self.params = params or {}
        self.records_key = records_key
        self.session = session or requests.Session()

    def extract(self) -> pd.DataFrame:
        """Fetch records from the API.

        Returns:
            DataFrame built from the API response records.

        Raises:
            ExtractionError: If the request fails or response is malformed.
        """
        try:
            response = self.session.get(
                self.url, headers=self.headers, params=self.params, timeout=30
            )
            response.raise_for_status()
            payload = response.json()

            records = payload.get(self.records_key, payload)
            if not isinstance(records, list):
                raise ExtractionError(
                    f"Expected a list under key '{self.records_key}', got {type(records)}"
                )

            df = pd.DataFrame(records)
            logger.info(
                f"ApiExtractor: fetched {len(df):,} rows from {self.url}",
                extra={"url": self.url, "rows": len(df)},
            )
            return df
        except ExtractionError:
            raise
        except Exception as exc:
            raise ExtractionError(f"API extraction failed: {exc}") from exc
