class CrickScriptError(Exception):
    def __init__(self, message: str, line: int) -> None:
        self.message = message
        self.line = line
        super().__init__(message)

    def format(self) -> str:
        return f"{self.prefix()} {self.message} at line {self.line}."

    def prefix(self) -> str:
        return "ERROR!"


class LexError(CrickScriptError):
    def prefix(self) -> str:
        return "NOBALL!"


class ParseError(CrickScriptError):
    def prefix(self) -> str:
        return "NOBALL!"


class CrickScriptRuntimeError(CrickScriptError):
    def prefix(self) -> str:
        return "WICKET!"
