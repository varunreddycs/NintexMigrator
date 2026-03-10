"""Custom exception classes for migration pipeline."""


class MigrationError(Exception):
    """Base class for migration-related errors."""


class XMLLoadError(MigrationError):
    """Raised when XML cannot be loaded or is invalid."""


class WorkflowParseError(MigrationError):
    """Raised when workflow parsing fails."""


class MappingError(MigrationError):
    """Raised for mapping configuration and conversion errors."""


class GenerationError(MigrationError):
    """Raised when output generation fails."""


class PipelineError(MigrationError):
    """Raised by the high-level conversion pipeline."""
