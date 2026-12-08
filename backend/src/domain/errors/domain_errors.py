"""Domain errors mapped cleanly by the presentation layer."""

from __future__ import annotations


class DomainError(Exception):
    """Base domain error with HTTP status code hint."""

    status_code: int = 500

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code


class ValidationDomainError(DomainError):
    status_code = 400


class NotFoundDomainError(DomainError):
    status_code = 404


class ConflictDomainError(DomainError):
    status_code = 409


class UnprocessableDomainError(DomainError):
    status_code = 422


class InfrastructureDomainError(DomainError):
    status_code = 503
