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
"""Converter for workflows to Renku workflow description."""

import tempfile
from pathlib import Path
from typing import Any, Dict, Optional, Union

from renku.core import errors
from renku.core.plugin import hookimpl
from renku.core.util import communication
from renku.core.util.os import get_absolute_path
from renku.core.util.yaml import write_yaml
from renku.domain_model.workflow.composite_plan import CompositePlan
from renku.domain_model.workflow.converters import IWorkflowConverter
from renku.domain_model.workflow.plan import Plan


class RenkuWorkflowFileExporter(IWorkflowConverter):
    """Export a ``CompositePlan`` or a ``Plan`` to Renku workflow file."""

    @hookimpl
    def workflow_format(self):
        """Workflow format name."""
        return self, ["renku"]

    @hookimpl
    def workflow_convert(  # type:ignore
        self,
        workflow: Union[CompositePlan, Plan],
        basedir: Path,
        output: Optional[Path],
        output_format: Optional[str],
        resolve_paths: Optional[bool],
        nest_workflows: Optional[bool],
    ) -> str:
        """Converts the specified workflow to renku workflow file."""
        pass

    @staticmethod
    def convert_composite_plan(plan: CompositePlan, path: Path):
        """Converts a composite plan to a workflow file."""
        pass

    @staticmethod
    def convert_plan(plan: Plan, path: Path):
        """Converts a Plan to Renku workflow file format."""
        pass

    @staticmethod
    def convert_step(step: Plan):
        """Converts a Plan to workflow file dict."""
        pass
