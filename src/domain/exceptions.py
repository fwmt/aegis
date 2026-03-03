class AegisDomainException(Exception):
    """Base exception for all domain-related errors in Aegis OS."""
    pass

class UnauthorizedRoleError(AegisDomainException):
    """Raised when a user attempts an action without the required active role or scope."""
    pass

class InvalidStatusTransitionError(AegisDomainException):
    """Raised when an invalid state transition is attempted (e.g., INACTIVE -> ACTIVE)."""
    pass

class ImmutableDecisionError(AegisDomainException):
    """Raised when attempting to modify a DecisionContract or finalized Decision."""
    pass

class SchemaViolationError(AegisDomainException):
    """Raised when an action violates the strictly defined schema logic."""
    pass

class AICapabilityViolationError(AegisDomainException):
    """Raised when an AI capability attempts to exceed its mandate (e.g., making a decision)."""
    pass

class ScaleBlockedError(AegisDomainException):
    """Raised when a scale or execution action is blocked (e.g., due to UNDER_REVIEW)."""
    pass
