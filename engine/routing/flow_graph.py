"""
=========================================================
CEP Flow Graph
Version : 0.4.0
Package : EP-08 Package-38
=========================================================

Represents the production flow as a graph.

Repository
      ↓
FlowGraph
      ↓
RoutePlanner
"""

from dataclasses import dataclass


# ---------------------------------------------------------
# Flow Node
# ---------------------------------------------------------

@dataclass
class FlowNode:

    code: str
    building: object


# ---------------------------------------------------------
# Flow Edge
# ---------------------------------------------------------

@dataclass
class FlowEdge:

    name: str

    source: FlowNode

    destination: FlowNode


# ---------------------------------------------------------
# Flow Graph
# ---------------------------------------------------------

class FlowGraph:

    def __init__(self):

        self.nodes = {}

        self.edges = []

    # -----------------------------------------------------

    def clear(self):

        self.nodes.clear()

        self.edges.clear()

    # -----------------------------------------------------

    def add_node(
        self,
        code,
        building
    ):

        if code not in self.nodes:

            self.nodes[code] = FlowNode(
                code,
                building
            )

        return self.nodes[code]

    # -----------------------------------------------------

    def add_edge(
        self,
        step_name,
        source_code,
        source_building,
        dest_code,
        dest_building
    ):

        src = self.add_node(
            source_code,
            source_building
        )

        dst = self.add_node(
            dest_code,
            dest_building
        )

        self.edges.append(

            FlowEdge(
                step_name,
                src,
                dst
            )

        )

    # -----------------------------------------------------

    def get_edges(self):

        return self.edges

    # -----------------------------------------------------

    def summary(self):

        print()

        print("Flow Graph")

        print("----------------------")

        print(
            f"Nodes : {len(self.nodes)}"
        )

        print(
            f"Edges : {len(self.edges)}"
        )

        print()

        for edge in self.edges:

            print(
                f"{edge.name:<20}"
                f"{edge.source.code}"
                " -> "
                f"{edge.destination.code}"
            )

        print()
