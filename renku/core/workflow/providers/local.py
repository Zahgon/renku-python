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
"""local machine executor provider."""

import contextlib
import itertools
import os
import subprocess
import traceback
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, Generator

import networkx as nx

from renku.core import errors
from renku.core.plugin import hookimpl
from renku.core.plugin.provider import RENKU_ENV_PREFIX
from renku.core.util import communication
from renku.domain_model.workflow.provider import IWorkflowProvider

if TYPE_CHECKING:
    from renku.domain_model.workflow.plan import Plan


class LocalWorkflowProvider(IWorkflowProvider):
    """A workflow executor provider on the local machine."""

    @hookimpl
    def workflow_provider(self):
        """Workflow provider name."""
        return self, "local"

    @hookimpl
    def workflow_execute(self, dag: nx.DiGraph, basedir: Path, config: Dict[str, Any]):
        """Executes a given workflow."""
        pass


def execute_plan(plan: "Plan"):
    """Execute a plan on the local machine."""
    pass


@contextlib.contextmanager
def get_plan_std_stream_mapping(plan: "Plan") -> Generator[Dict[str, Any], None, None]:
    """Return the mapping between std streams and file paths for a plan."""
    pass


def get_workflow_parameters_env_vars(workflow: "Plan") -> Dict[str, str]:
    """Get env vars for all workflow inputs/outputs/parameters."""
    pass
