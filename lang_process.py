from typing import Literal
from logical_elements import *


class CircuitConnectStruct:
    from_element: LogicalElementBase
    out_number: int
    to_element: LogicalElementBase
    to_element_name: str
    inp_number: int

    def __init__(self, from_element: LogicalElementBase, out_number: int,
                 to_element: LogicalElementBase, to_element_name: str, inp_number: int):
        self.from_element = from_element
        self.out_number = out_number
        self.to_element = to_element
        self.to_element_name = to_element_name
        self.inp_number = inp_number

    def spread_signal(self):
        output = self.from_element.get_output(self.out_number)
        self.to_element.change_input(self.inp_number, output)

    def get_instant_distribution(self) -> bool:
        return self.to_element.instant_distribution


class LogicCircuit:
    elements: dict[str, LogicalElementBase] = {}
    connections: dict[str, list[CircuitConnectStruct]] = {}
    event_queue: list[str] = []
    instant_event_queue: list[str] = []
    initialize: bool = True
    always_updated_elements: list[str] = []

    def tact(self):
        if self.initialize:
            self.initialization()
            self.initialize = False
            return
        new_event_queue = []
        for element in self.event_queue:
            if not self.connections.get(element, False):
                continue
            for connect in self.connections[element]:
                connect.spread_signal()
                if connect.get_instant_distribution():
                    self.instant_event_queue.append(connect.to_element_name)
                else:
                    new_event_queue.append(connect.to_element_name)
        self.event_queue = new_event_queue
        self.instant_event_processing()
        new_event_queue = []
        for element in set(self.event_queue + self.always_updated_elements):
            if self.elements[element].calculate():
                new_event_queue.append(element)
        self.event_queue = new_event_queue

    def initialization(self):
        for element in self.connections:
            for connect in self.connections[element]:
                connect.spread_signal()
                if connect.get_instant_distribution():
                    self.instant_event_queue.append(connect.to_element_name)
        self.instant_event_processing(True)
        new_event_queue = []
        for element in self.elements:
            if self.elements[element].calculate():
                new_event_queue.append(element)
        self.event_queue = new_event_queue

    def instant_event_processing(self, initialization: bool = False):
        while self.instant_event_queue:
            new_instant_event_queue = []
            for element in set(self.instant_event_queue):
                if self.elements[element].calculate():
                    new_instant_event_queue.append(element)
            self.instant_event_queue = new_instant_event_queue
            new_instant_event_queue = []
            for element in self.instant_event_queue:
                if not self.connections.get(element, False):
                    continue
                for connect in self.connections[element]:
                    connect.spread_signal()
                    if connect.get_instant_distribution():
                        new_instant_event_queue.append(connect.to_element_name)
                    elif not initialization:
                        self.event_queue.append(connect.to_element_name)
            self.instant_event_queue = new_instant_event_queue

    def add_element(self, element_name: str, element_type: str):
        element = resolve_element(element_type)
        self.elements[element_name] = element
        if element.always_updated:
            self.always_updated_elements.append(element_name)

    def add_connection(self, from_element_name: str, out_number: int,
                       to_element_name: str, inp_number: int):
        from_element = self.elements[from_element_name]
        to_element = self.elements[to_element_name]
        if self.connections.get(from_element_name, False):
            self.connections[from_element_name].append(CircuitConnectStruct(from_element, out_number, to_element,
                                                                            to_element_name, inp_number))
        else:
            self.connections[from_element_name] = [CircuitConnectStruct(from_element, out_number, to_element,
                                                                        to_element_name, inp_number)]

    def debug_info(self):
        for element in self.elements:
            print(f"name: {element}, inp: {self.elements[element].inputs}, out: {self.elements[element].outputs}")


def parse_elem_conn(elem_conn: str) -> tuple[str, int]:
    if "." in elem_conn:
        element, pin = elem_conn.split(".")
        return element, int(pin)
    return elem_conn, 0


class Parser:
    elements_inp_stat: dict[str, dict[int, int]] = {}
    lines: list[str]
    parsing_type: Literal["elements", "scheme"] = None
    logic_circuit: LogicCircuit
    index: int = 0

    def __init__(self, file_path: str):
        self.logic_circuit = LogicCircuit()
        with open(file_path, "r") as file:
            self.lines = file.readlines()
        for i in range(len(self.lines)):
            self.lines[i] = self.lines[i].rstrip("\n")
            self.lines[i] = self.lines[i].replace(" ", "")

    def get_line(self) -> str:
        return self.lines[self.index]

    def parse(self) -> LogicCircuit:
        while self.index < len(self.lines):
            self.parsing_mode()
            self.index += 1
        return self.logic_circuit

    def parsing_mode(self):
        line = self.get_line()
        if not line:
            return
        elif line == "[elements]":
            self.parsing_type = "elements"
            return
        elif line == "[scheme]":
            self.parsing_type = "scheme"
            return
        if self.parsing_type == "elements":
            self.parse_element()
        elif self.parsing_type == "scheme":
            self.parse_scheme()

    def parse_element(self):
        line = self.get_line()
        element_name, element_type = line.split(":")
        self.logic_circuit.add_element(element_name, element_type)

    def parse_scheme(self):
        line = self.get_line()
        from_elem, to_elem = line.split("->")
        from_elem_name, out_number = parse_elem_conn(from_elem)
        to_elem_name, inp_number = parse_elem_conn(to_elem)
        self.logic_circuit.add_connection(from_elem_name, out_number, to_elem_name, inp_number)
        if self.elements_inp_stat.setdefault(to_elem_name, {}).setdefault(inp_number, 1) > 1:
            raise RuntimeError("only one output can be connected to one input")
        else:
            self.elements_inp_stat[to_elem_name][inp_number] += 1
