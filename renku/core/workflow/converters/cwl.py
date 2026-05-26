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
"""Converter for workflows to CWL."""

import os
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union, cast
from uuid import uuid4

import cwl_utils.parser.cwl_v1_2 as cwl

from renku.core import errors
from renku.core.plugin import hookimpl
from renku.core.plugin.provider import RENKU_ENV_PREFIX
from renku.core.util.yaml import dumps_yaml, write_yaml
from renku.core.workflow.model.concrete_execution_graph import ExecutionGraph
from renku.domain_model.workflow.composite_plan import CompositePlan
from renku.domain_model.workflow.converters import IWorkflowConverter
from renku.domain_model.workflow.parameter import DIRECTORY_MIME_TYPE, CommandInput, CommandOutput, CommandParameter
from renku.domain_model.workflow.plan import Plan


class CommandLineTool(cwl.CommandLineTool):
    """CommandLineTool that supports empty outputs."""

    def get_dict(self):
        """Set outputs to empty if not set."""
        pass


class WorkflowStep(cwl.WorkflowStep):
    """WorkflowStep that supports empty outputs."""

    def get_dict(self):
        """Set out to empty if not set."""
        pass


def _get_argument_type(value):
    """Get the type of a command line argument."""
    pass


class CWLExporter(IWorkflowConverter):
    """Converts a ``CompositePlan`` or a ``Plan`` to CWL format."""

    @hookimpl
    def workflow_format(self):
        """Workflow format name."""
        return (self, ["cwl"])

    @hookimpl
    def workflow_convert(  # type: ignore
        self,
        workflow: Union[CompositePlan, Plan],
        basedir: Path,
        output: Optional[Path],
        output_format: Optional[str],
        resolve_paths: Optional[bool],
        nest_workflows: Optional[bool],
    ) -> str:
        """Converts the specified workflow to CWL format.

        Args:
            worflow(Union[CompositePlan, Plan]): The plan or composite plan to be converted to cwl.
            basedir(Path): The path of the base location used as a prefix for all workflow input and outputs.
            output(Optional[Path]): The file where the CWL specification should be saved,
                if None then no file is created.
            output_format(Optional[str]): Not used. Only YAML is generated, regardless of what is provided.
            resolve_paths(Optional[bool]): Whether to make all paths absolute and resolve all symlinks,
                True by default.
            nest_workflows(Optional[bool]): Whether nested CWL workflows should be used or each sub-workflow should be
                a separate file, False by default.

        Returns:
            The contents of the CWL workflow as string. If nested workflows are used then only the parent
            specification is returned.
        """
        pass


    @staticmethod
    def _convert_composite(workflow: CompositePlan, basedir: Path, resolve_paths: bool) -> cwl.Workflow:
        """Converts a composite plan to a CWL file."""
        pass

    @staticmethod
    def _convert_step(workflow: Plan, basedir: Path, resolve_paths: bool) -> CommandLineTool:
        """Converts a single workflow step to a CWL CommandLineTool."""
        pass

    @staticmethod
    def _convert_parameter(parameter: CommandParameter):
        """Converts an parameter to a CWL input."""
        pass

    @staticmethod
    def _convert_input(input: CommandInput, basedir: Path, resolve_paths: bool):
        """Converts an input to a CWL input."""
        pass

    @staticmethod
    def _convert_output(output: CommandOutput):
        """Converts an output to a CWL output."""
        pass
