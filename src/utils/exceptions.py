class RUPAException(Exception):
    """Base exception for Reddit User Persona Agent."""
    pass

class ValidationError(RUPAException):
    pass

class APIError(RUPAException):
    pass

class StorageError(RUPAException):
    pass
