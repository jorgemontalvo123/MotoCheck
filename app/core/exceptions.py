class MotoCheckError(Exception):
    def __init__(self, message: str, code: str = "ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


class NotFoundError(MotoCheckError):
    def __init__(self, message: str):
        super().__init__(message, code="NOT_FOUND")


class ConflictError(MotoCheckError):
    def __init__(self, message: str):
        super().__init__(message, code="CONFLICT")


class BusinessRuleError(MotoCheckError):
    def __init__(self, message: str):
        super().__init__(message, code="BUSINESS_RULE_VIOLATION")


class ValidationError(MotoCheckError):
    def __init__(self, message: str):
        super().__init__(message, code="VALIDATION_ERROR")