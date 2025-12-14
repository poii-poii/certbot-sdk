class CertbotError(RuntimeError):
    """Base error for the SDK."""


class CertbotNotFoundError(CertbotError):
    """Raised when certbot binary is not found."""


class CertbotExecutionError(CertbotError):
    """Raised when certbot returns a non-zero exit code."""

    def __init__(self, message: str, returncode: int, stdout: str, stderr: str):
        super().__init__(message)
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr
