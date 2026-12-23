class ModelError(Exception):
    """Base exception for all model-related errors."""


class ModelUnavailable(ModelError):
    """The model is unavailable after a recoverable failure."""


class RequestRejected(ModelError):
    """The model rejected a request that should not be retried."""


class InvalidResponse(ModelError):
    """The model returned an invalid or unexpected response."""