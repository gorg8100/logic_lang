from typing import Union


class LogicalValue:
    value: int

    def __init__(self, value: int):
        self.value = value

    def __str__(self) -> str:
        if self == -1:
            return "u"
        return str(self.value)

    def __repr__(self):
        return str(self)

    def __eq__(self, other: Union["LogicalValue", int]) -> bool:
        if isinstance(other, LogicalValue):
            return self.value == other.value
        elif isinstance(other, int):
            return self.value == other
        raise RuntimeError

    def __and__(self, other: "LogicalValue") -> "LogicalValue":
        if self != -1 and other != -1:
            return LogicalValue(self.value and other.value)
        else:
            if self == 0 or other == 0:
                return LogicalValue(0)
            return LogicalValue(-1)

    def __or__(self, other: "LogicalValue") -> "LogicalValue":
        if self != -1 and other != -1:
            return LogicalValue(self.value or other.value)
        else:
            if self == 1 or other == 1:
                return LogicalValue(1)
            return LogicalValue(-1)

    def __invert__(self) -> "LogicalValue":
        if self != -1:
            return LogicalValue(int(not self.value))
        else:
            return LogicalValue(-1)
