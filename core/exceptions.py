"""
Custom exceptions for the application.
"""
from fastapi import HTTPException
from typing import Any, Dict, Optional


class AgentException(Exception):
    """Base exception for agent-related errors."""
    pass


class AccountNotFound(AgentException):
    """Raised when an account is not found."""
    pass


class FacilityNotFound(AgentException):
    """Raised when a facility is not found."""
    pass


class NoteNotFound(AgentException):
    """Raised when a note is not found."""
    pass


class InvalidRequest(AgentException):
    """Raised when a request is invalid."""
    pass


class DatabaseError(AgentException):
    """Raised when a database error occurs."""
    pass


def handle_exception(error: Exception) -> HTTPException:
    """Convert custom exceptions to HTTP exceptions."""
    error_mapping = {
        AccountNotFound: (404, "Account not found"),
        FacilityNotFound: (404, "Facility not found"),
        NoteNotFound: (404, "Note not found"),
        InvalidRequest: (400, "Invalid request"),
        DatabaseError: (500, "Database error"),
    }
    
    error_type = type(error)
    if error_type in error_mapping:
        status_code, detail = error_mapping[error_type]
        return HTTPException(status_code=status_code, detail=detail)
    
    # Default error
    return HTTPException(status_code=500, detail=str(error))

