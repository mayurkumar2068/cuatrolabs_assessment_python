"""Custom application exceptions."""


class AppException(Exception):
    """Base exception for application errors."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class BookingNotFoundError(AppException):
    """Raised when booking does not exist or is cancelled."""

    def __init__(self, message: str = "Booking not found or already cancelled"):
        super().__init__(message, status_code=404)


class SlotAlreadyBookedError(AppException):
    """Raised when slot is already booked for the partner."""

    def __init__(self, message: str = "SLOT_ALREADY_BOOKED"):
        super().__init__(message, status_code=409)


class InvalidRequestError(AppException):
    """Raised for invalid request data."""

    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class AlreadyCancelledError(AppException):
    """Raised when booking is already cancelled."""

    def __init__(self, message: str = "Already cancelled"):
        super().__init__(message, status_code=400)
