class AppExceptions(Exception):
    def __init__(self, message : str, status : int = 400):
        self.message = message
        self.status = status
        super().__init__(message)


class InputFieldCannotBeEmpty(AppExceptions):
    def __init__(self, message : str = "Input Field Cannot be Empty"):
        super().__init__(message, status = 422)

class InputValidEmail(AppExceptions):
    def __init__(self, message : str = "Input an valid Email address."):
        super().__init__(message, status = 422)

class PasswordLength(AppExceptions):
    def __init__(self, message : str = "Password must be 8 characters."):
        super().__init__(message, status = 422)

class EmailAlreadyExist(AppExceptions):
    def __init__(self, message : str = "Email already exits."):
        super().__init__(message, status = 409)

class EmailDoesNotExist(AppExceptions):
    def __init__(self, message : str = "Email Does not exist."):
        super().__init__(message, status=409)