class TRCException(Exception):
    def __init__(
        self, message: str = "Application error", error_code: str = "APPLICATION_ERROR"
    ):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class NotFoundException(TRCException):
    def __init__(
        self,
        message: str = "Resource not found",
        error_code: str = "RESOURCE_NOT_FOUND",
    ):
        super().__init__(message, error_code)


class ConflictException(TRCException):
    def __init__(
        self,
        message: str = "Resource conflict",
        error_code: str = "RESOURCE_CONFLICT",
    ):
        super().__init__(message, error_code)


class ForbiddenException(TRCException):
    def __init__(
        self,
        message: str = "Operation forbidden",
        error_code: str = "OPERATION_FORBIDDEN",
    ):
        super().__init__(message, error_code)
