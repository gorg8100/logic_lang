from typing import Union, final
from abc import ABC, abstractmethod
from logical_value import LogicalValue
import copy


class LogicalElementBase(ABC):
    need_calculation: bool = True
    instant_distribution: bool = False
    always_updated: bool = False

    inputs: Union[list[LogicalValue], None]
    outputs: Union[list[LogicalValue], None]

    @abstractmethod
    def __init__(self):
        pass

    def __str__(self):
        return f"name: {self.__class__.__name__}; inp: {self.inputs}; out: {self.outputs}"

    def __repr__(self):
        return str(self)

    def change_input(self, number: int, value: LogicalValue) -> None:
        if self.inputs is None:
            raise RuntimeError(f"the {self.__class__.__name__} has no inputs")
        self.inputs[number] = value

    @abstractmethod
    def logic(self) -> None:
        pass

    @final
    def calculate(self) -> bool:
        if self.need_calculation:
            old_outputs = copy.deepcopy(self.outputs)
            self.logic()
            return self.outputs != old_outputs
        return False

    def get_output(self, number: int) -> LogicalValue:
        if self.outputs is None:
            raise RuntimeError(f"the {self.__class__.__name__} has no outputs")
        return self.outputs[number]


class ConnectElem(LogicalElementBase):
    instant_distribution = True

    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = self.inputs[0]


class AndElem(LogicalElementBase):
    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1), LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = self.inputs[0] & self.inputs[1]


class OrElem(LogicalElementBase):
    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1), LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = self.inputs[0] | self.inputs[1]


class NotElem(LogicalElementBase):
    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = ~self.inputs[0]


class NorElem(LogicalElementBase):
    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1), LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = ~(self.inputs[0] | self.inputs[1])


class NandElem(LogicalElementBase):
    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1), LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        self.outputs[0] = ~(self.inputs[0] & self.inputs[1])


class Const0Elem(LogicalElementBase):
    need_calculation = False

    inputs = None
    outputs: list[LogicalValue]

    def __init__(self):
        self.outputs = [LogicalValue(0)]

    def logic(self):
        pass


class Const1Elem(LogicalElementBase):
    need_calculation = False

    inputs = None
    outputs: list[LogicalValue]

    def __init__(self):
        self.outputs = [LogicalValue(1)]

    def logic(self):
        pass


class ClockGenerator(LogicalElementBase):
    always_updated = True

    inputs = None
    outputs: list[LogicalValue]

    interval: int = 1
    tact_counter: int = 0

    def __init__(self):
        self.outputs = [LogicalValue(0)]

    def logic(self):
        self.tact_counter += 1
        if self.tact_counter == self.interval:
            self.outputs[0] = ~self.outputs[0]
            self.tact_counter = 0


class Resolver1(LogicalElementBase):
    instant_distribution = True

    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        if self.inputs == -1:
            self.outputs[0] = LogicalValue(1)
        else:
            self.outputs[0] = self.inputs[0]


class Resolver0(LogicalElementBase):
    instant_distribution = True

    inputs: list[LogicalValue]
    outputs: list[LogicalValue]

    def __init__(self):
        self.inputs = [LogicalValue(-1)]
        self.outputs = [LogicalValue(-1)]

    def logic(self):
        if self.inputs == -1:
            self.outputs[0] = LogicalValue(0)
        else:
            self.outputs[0] = self.inputs[0]


def resolve_element(name: str) -> LogicalElementBase:
    resolver_dict = {"connect": ConnectElem, "and": AndElem, "or": OrElem, "not": NotElem,
                     "nor": NorElem, "nand": NandElem, "const0": Const0Elem, "const1": Const1Elem,
                     "clock_generator": ClockGenerator, "resolver1": Resolver1, "resolver0": Resolver0}
    return resolver_dict[name]()
