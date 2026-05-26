# Copyright Swiss Data Science Center (SDSC). A partnership between
# École Polytechnique Fédérale de Lausanne (EPFL) and
# Eidgenössische Technische Hochschule Zürich (ETHZ).
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Activity graph view model."""

from datetime import datetime
from itertools import repeat
from textwrap import shorten
from typing import TYPE_CHECKING, Any, Callable, List, Optional, Tuple

from renku.core import errors

if TYPE_CHECKING:
    from grandalf.graphs import Edge

    from renku.command.view_model.text_canvas import Point, TextCanvas

MAX_NODE_LENGTH = 40


class NodeViewer:
    """Gets width/height for a display node."""

    def __init__(self, text):
        lines = text.splitlines()
        self.w = max([len(line) for line in lines]) + 2
        self.h = len(lines) + 2


class ActivityGraphViewModel:
    """A view model for outputting a directed activity graph."""

    def __init__(self, graph):
        self.graph = graph

    def _format_vertex(self, node, columns: List[Callable]) -> Tuple[str, bool, Any]:
        """Return vertex text for a node.

        Args:
            node: The node to format.
            columns (List[str]): The fields to include in the node text.

        Returns:
            Tuple[str, bool, Any]: Tuple of string representation of node, whether or not
                it is an Activity and the Activity if it is.
        """
        pass

    def _subgraph_order_key(self, subgraph) -> datetime:
        """Return a sorting key for ordering subgraphs.

        Subgraphs are ordered by the ended_at_time of the lastest activities in them.

        Args:
            subgraph: Subgraph to get an order key for.

        Returns:
            datetime: The latest activity time in the subgraph.
        """
        pass

    def _format_vertex_raw(self, node, columns: List[Callable]) -> str:
        """Return vertex text for a node.

        Args:
            node: The node to format.
            columns (List[Callable]): The fields to include in the node text.

        Returns:
            string representation of node
        """
        pass

    def _get_lambda_columns(self, columns):
        """Return lambda columns.

        Args:
            columns (str): comma-separated column names.

        Returns:
            List[Callable] lambda columns
        """
        pass

    def layout_graph(self, columns):
        """Create a Sugiyama layout of the graph.

        Args:
            columns: Columns to show as node text.
        """
        pass

    def _add_edges_to_canvas(
        self, edges: List["Edge"], canvas: "TextCanvas", existing_edges: List["Edge"], min_y
    ) -> Tuple[int, str]:
        """Add an edge to a canvas object.

        Makes sure overlapping edges don't have the same color.

        Args:
            edges(List["Edge"]): Sub-edges of the edge to add.
            canvas("TextCanvas"): Canvas to add edge to.
            existing_edges(List["Edge"]): Already existing edges on canvas.
            min_y: Starting y coordinate inside canvas.

        Returns:
            Tuple[int, str]: Ending y coordinate after edge is added and color used for edge.
        """
        pass

    def dot_representation(self, columns: str) -> str:
        """Return the graph as a Graphviz Dot string.

        Args:
            columns(str): Columns to include in node text.

        Returns:
            string representing the Graphviz Dot graph
        """
        pass

    def text_representation(
        self, columns: str, color: bool = True, ascii=False
    ) -> Tuple[Optional[str], Optional[List[List[Tuple["Point", "Point", Any]]]]]:
        """Return an ascii representation of the graph.

        Args:
            columns(str): Columns to include in node text.
            color(bool, optional): Whether to render in color or not (Default value = True).
            ascii: Whether to use only ascii characters or also UTF8  (Default value = False).

        Returns:
            Tuple[str, List[List[Tuple[Point, Point, Any]]]]: Tuple of rendered canvas text and coordinates
                of nodes within canvas.
        """
        pass


ACTIVITY_GRAPH_COLUMNS = {
    "command": lambda a: " ".join(a.plan_with_values.to_argv(with_streams=True)),
    "id": lambda a: a.id,
    "date": lambda a: a.ended_at_time.isoformat(),
    "plan": lambda a: a.plan_with_values.name,
}
