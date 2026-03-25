"""Custom exceptions for the pipeline."""


class PipelineError(Exception):
    """Base exception for all pipeline errors."""


class ExtractionError(PipelineError):
    """Raised when data extraction fails."""


class TransformationError(PipelineError):
    """Raised when data transformation fails."""


class LoadError(PipelineError):
    """Raised when data loading fails."""


class ValidationError(PipelineError):
    """Raised when schema validation fails."""


class ConfigurationError(PipelineError):
    """Raised when configuration is missing or invalid."""


class RegistryError(PipelineError):
    """Raised when a component is not found in the registry."""
