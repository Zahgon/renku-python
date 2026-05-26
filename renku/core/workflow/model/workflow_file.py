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
"""Models to represent a workflow definition file."""

from __future__ import annotations

import itertools
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, List, Optional, Sequence, Type, TypeVar, Union, cast, overload

import bashlex
from bashlex.ast import nodevisitor
from bashlex.errors import ParsingError

from renku.command.command_builder import inject
from renku.core import errors
from renku.core.interface.plan_gateway import IPlanGateway
from renku.core.interface.project_gateway import IProjectGateway
from renku.core.util import communication
from renku.core.util.datetime8601 import local_now
from renku.core.util.os import are_paths_equal, is_subpath
from renku.core.util.util import to_string
from renku.core.workflow.plan import get_latest_plan, is_plan_removed
from renku.core.workflow.run import get_valid_parameter_name, get_valid_plan_name
from renku.domain_model.project_context import project_context
from renku.domain_model.workflow.parameter import (
    CommandInput,
    CommandOutput,
    CommandParameter,
    HiddenInput,
    MappedIOStream,
    generate_parameter_name,
)
from renku.domain_model.workflow.plan import get_duplicate_arguments_names
from renku.domain_model.workflow.workflow_file import WorkflowFileCompositePlan, WorkflowFilePlan


class WorkflowFile:
    """A workflow definition file."""

    def __init__(
        self,
        path: Union[Path, str],
        steps: List[Step],
        name: str,
        description: Optional[str] = None,
        keywords: Optional[List[str]] = None,
    ):
        self.path: str = str(path)
        self.steps: List[Step] = steps
        self.name: str = name
        self.description: Optional[str] = description
        self.keywords: List[str] = [str(k) for k in keywords] if keywords else []

        self.qualified_name = name

        self.validate()
        self.set_missing_names()

    @inject.autoparams("project_gateway")
    def to_plan(self, project_gateway: IProjectGateway) -> WorkflowFileCompositePlan:
        """Convert a workflow file to a CompositePlan."""
        project_id = project_gateway.get_project().id

        workflow_file_root_plan = WorkflowFileCompositePlan(
            date_created=None,
            derived_from=None,
            description=self.description,
            id=WorkflowFileCompositePlan.generate_id(path=self.path),
            keywords=self.keywords.copy(),
            name=self.qualified_name,
            path=self.path,
            plans=[s.to_plan(project_id=project_id) for s in self.steps],
            project_id=project_id,
        )

        # NOTE: Make derivative chains and potentially re-use existing plans
        return calculate_derivatives(workflow_file_root_plan)

    def validate(self):
        """Validate a workflow file."""

        def validate_plan_name(name, kind="Workflow file"):
            valid_name = get_valid_plan_name(name)
            if valid_name != name:
                raise errors.ParseError(f"{kind} name is invalid: '{name}' (Hint: '{valid_name}' is valid)")

        def is_name_reserved(name) -> bool:
            return name in ["inputs", "outputs", "parameters"]

        def validate_step(step):
            validate_plan_name(name=step.name, kind="Step")

            for parameter in itertools.chain(step.inputs, step.outputs, step.parameters):
                if parameter.name:
                    valid_name = get_valid_parameter_name(parameter.name)
                    if valid_name != parameter.name:
                        raise errors.ParseError(
                            f"Parameter name in step '{step.name}' is invalid: '{parameter.name}' "
                            f"(Hint: '{valid_name}' is valid)"
                        )

                    if is_name_reserved(parameter.name):
                        raise errors.ParseError(
                            "Names 'inputs', 'outputs', and 'parameters' are reserved and cannot be used as parameter "
                            f"name in step '{step.name}'"
                        )

            for parameter in itertools.chain(step.inputs, step.outputs):
                if not is_subpath(parameter.path, project_context.path):
                    raise errors.UsageError(
                        "The input/output file or directory is not in the repository. Only files in the repository are "
                        "currently supported.\nHint: Specify it as a parameter instead."
                        "\n\n\t" + str(parameter.path) + "\n\n"
                    )

            duplicates = get_duplicate_arguments_names(plan=step)
            if duplicates:
                duplicates_string = ", ".join(sorted(duplicates))
                raise errors.ParseError(f"Duplicate input, output or parameter names found: {duplicates_string}")

        validate_plan_name(self.name)

        for s in self.steps:
            if s.name == self.name:
                raise errors.ParseError(f"Step '{s.name}' cannot have the same name as the workflow file")
            validate_step(s)

    def set_missing_names(self):
        """Set missing names for attributes."""

        def is_name_unique(name, step) -> bool:
            for parameter in itertools.chain(step.inputs, step.outputs, step.parameters):
                if parameter.name == name:
                    return False
            return True

        def is_name_reserved(name) -> bool:
            return name in ["inputs", "outputs", "parameters"]

        for step in self.steps:
            for parameter in itertools.chain(step.inputs, step.outputs, step.parameters):
                if not parameter.name:
                    # NOTE: Use prefix as the name if it's unique
                    if parameter.prefix:
                        valid_name = get_valid_parameter_name(parameter.prefix.strip(" -="))
                        if is_name_unique(name=valid_name, step=step) and not is_name_reserved(valid_name):
                            parameter.name = valid_name
                            continue

                    kind = parameter.__class__.__name__.lower()
                    parameter.name = generate_parameter_name(parameter=parameter, kind=kind)


class Step:
    """A single step in a workflow file."""

    def __init__(
        self,
        *,
        command: str,
        date_created: Optional[datetime] = None,
        description: Optional[str] = None,
        inputs: Optional[List[Input]] = None,
        keywords: Optional[List[str]] = None,
        name: str,
        original_command: Optional[str] = None,
        outputs: Optional[List[Output]] = None,
        parameters: Optional[List[Parameter]] = None,
        path: Union[Path, str],
        success_codes: Optional[List[int]] = None,
        workflow_file_name: str,
    ):
        self.command: str = command
        self.date_created = date_created or local_now()
        self.description: Optional[str] = description
        self.inputs: List[Input] = inputs or []
        self.keywords: List[str] = [str(k) for k in keywords] if keywords else []
        self.name: str = name
        # NOTE: Keep a copy of command since we will modify it during processing
        self.original_command = command if original_command is None else original_command
        self.outputs: List[Output] = outputs or []
        self.parameters: List[Parameter] = parameters or []
        self.path: str = str(path)
        self.success_codes: List[int] = success_codes or []

        self.qualified_name = generate_qualified_plan_name(workflow_file_name=workflow_file_name, step_name=name)

        StepCommandParser(step=self).parse_command()

    def to_plan(self, project_id: str) -> WorkflowFilePlan:
        """Convert a step to a WorkflowFilePlan."""
        id = WorkflowFilePlan.generate_id(path=self.path, name=self.name)

        # NOTE: Add the workflow file itself as a hidden dependency
        workflow_file = HiddenInput(
            default_value=self.path,
            description="Workflow file",
            id=CommandInput.generate_id(plan_id=id, name="workflow-file", postfix="workflow-file"),
            mapped_to=None,
            name="workflow-file",
            position=None,
            postfix="workflow-file",
            prefix=None,
        )

        return WorkflowFilePlan(
            command=self.command,
            date_created=self.date_created,
            derived_from=None,  # NOTE: We create the derivatives chain later
            description=self.description,
            hidden_inputs=[workflow_file],
            id=id,
            inputs=[p.to_command_input(plan_id=id, index=i) for i, p in enumerate(self.inputs, start=1)],
            keywords=self.keywords.copy(),
            name=self.qualified_name,
            outputs=[p.to_command_output(plan_id=id, index=i) for i, p in enumerate(self.outputs, start=1)],
            parameters=[p.to_command_parameter(plan_id=id, index=i) for i, p in enumerate(self.parameters, start=1)],
            path=self.path,
            project_id=project_id,
            success_codes=self.success_codes.copy(),
        )

    def __repr__(self) -> str:
        return f"<Step {self.name}: {self.command}>"


class BaseParameter:
    """Base class for Input, Output, and Parameter."""

    def __init__(
        self,
        description: Optional[str] = None,
        implicit: bool = False,
        name: Optional[str] = None,
        name_set_by_user: Optional[bool] = None,
        position: Optional[int] = None,
        prefix: Optional[str] = None,
    ):
        self.description: Optional[str] = description
        self.implicit: bool = implicit
        self.name: Optional[str] = name
        self.name_set_by_user: bool = bool(name) if name_set_by_user is None else name_set_by_user
        self.position: Optional[int] = position
        self.prefix: Optional[str] = prefix


BaseParameterType = TypeVar("BaseParameterType", bound=BaseParameter)


class Parameter(BaseParameter):
    """A parameter for a workflow file."""

    def __init__(self, value: Any, **kwargs):
        super().__init__(**kwargs)
        self.value: Any = value

        if not value:
            raise errors.ParameterError("Attribute 'value' must be set for 'Parameter' instances")

    def to_command_parameter(self, plan_id: str, index: int) -> CommandParameter:
        """Convert to a Plan parameter."""
        postfix = self.name if self.name_set_by_user else str(index)

        return CommandParameter(
            default_value=self.value,
            derived_from=None,
            description=self.description,
            id=CommandParameter.generate_id(plan_id=plan_id, name=self.name, postfix=postfix),
            name=self.name,
            name_set_by_user=self.name_set_by_user,
            position=self.position,
            postfix=postfix,
            prefix=self.prefix,
        )


class HiddenParameter(Parameter):
    """A parameter that isn't defined by user and is created by Renku."""


class BasePath(BaseParameter):
    """Base for workflow Input/Output."""

    def __init__(self, path: str, mapped_to: Optional[str] = None, persist: bool = True, **kwargs):
        super().__init__(**kwargs)
        self.mapped_to: Optional[str] = mapped_to.lower().strip() if mapped_to else None
        self.path: str = path
        self.persist: bool = persist

        if not path:
            raise errors.ParameterError(f"Attribute 'path' must be set for '{self.__class__.__name__}' instances")


class Input(BasePath):
    """An input to a workflow file."""

    def to_command_input(self, plan_id: str, index: int) -> CommandInput:
        """Convert to a Plan input."""
        postfix = self.name if self.name_set_by_user else str(index)
        return CommandInput(
            default_value=self.path,
            derived_from=None,
            description=self.description,
            encoding_format=None,
            id=CommandInput.generate_id(plan_id=plan_id, name=self.name, postfix=postfix),
            mapped_to=MappedIOStream.from_str(self.mapped_to) if self.mapped_to else None,
            name=self.name,
            name_set_by_user=self.name_set_by_user,
            position=self.position,
            postfix=postfix,
            prefix=self.prefix,
        )


class Output(BasePath):
    """An output from a workflow file."""

    def to_command_output(self, plan_id: str, index: int) -> CommandOutput:
        """Convert to a Plan output."""
        postfix = self.name if self.name_set_by_user else str(index)
        path = Path(self.path)
        create_folder = not path.exists() and path.parent.resolve() != Path.cwd()

        return CommandOutput(
            create_folder=create_folder,
            default_value=self.path,
            derived_from=None,
            description=self.description,
            encoding_format=None,
            id=CommandOutput.generate_id(plan_id=plan_id, name=self.name, postfix=postfix),
            mapped_to=MappedIOStream.from_str(self.mapped_to) if self.mapped_to else None,
            name=self.name,
            name_set_by_user=self.name_set_by_user,
            position=self.position,
            postfix=postfix,
            prefix=self.prefix,
        )


def generate_qualified_plan_name(workflow_file_name: str, step_name: str) -> str:
    """Generate name for ``WorkflowFile`` and ``Step``."""
    # NOTE: Call ``as_posix()`` to convert Windows paths to posix paths to have a platform-independent name
    return f"{workflow_file_name}.{step_name}"


@inject.autoparams("plan_gateway")
def calculate_derivatives(
    plan: Union[WorkflowFileCompositePlan, WorkflowFilePlan],
    plan_gateway: IPlanGateway,
    sequence: Optional[itertools.count] = None,
) -> Union[WorkflowFileCompositePlan, WorkflowFilePlan]:
    """Check for existing plans and set derivative chain if needed.

    Args:
        plan(Union[WorkflowFileCompositePlan, WorkflowFilePlan]): The potential derivative plan.
        plan_gateway(IPlanGateway): ``PlanGateway`` instance.
        sequence(Optional[itertools.count]): sequence is used to generate deterministic IDs in case a previous ID
             cannot be used for a plan (e.g. when a plan was deleted and re-executed) (Default value = False).

    Returns:
        Union[WorkflowFileCompositePlan, WorkflowFilePlan]: An existing plan, if found and is the same; otherwise, the
            passed-in ``plan``.
    """

    def get_next_sequence_value() -> int:
        nonlocal sequence

        if not sequence:
            sequence = itertools.count(0)

        return next(sequence)

    existing_plan = plan_gateway.get_by_id(plan.id)
    existing_plan = get_latest_plan(plan=existing_plan)

    if not existing_plan:
        # NOTE: We need to check sub-plans
        assign_new_id = False
        create_derivatives = False
    elif is_plan_removed(existing_plan):
        # NOTE: The plan was deleted. Re-call with the next sequence ID
        sequence_value = get_next_sequence_value()
        plan.assign_new_id(sequence=sequence_value)
        return calculate_derivatives(plan=plan, sequence=sequence)
    elif not isinstance(existing_plan, type(plan)):
        # NOTE: A plan with the same ID existing that is not part of a workflow file, so, we cannot form a derivation
        # chain. Re-call with the next sequence ID.
        # should be improbable. Just change the ID. This also makes it impossible to ever form a derivation chain.
        sequence_value = get_next_sequence_value()
        plan.assign_new_id(sequence=sequence_value)
        return calculate_derivatives(plan=plan, sequence=sequence)
    elif plan.is_equal_to(existing_plan):  # type: ignore
        # NOTE: It's the same plan, so, re-use the existing one (which also re-uses sub-plans if any).
        return existing_plan  # type: ignore
    else:
        assign_new_id = True
        create_derivatives = True

    if assign_new_id:
        # NOTE: No need to pass ``sequence`` here since this ID doesn't need to be stable
        plan.assign_new_id()

    if create_derivatives:
        assert existing_plan  # NOTE: To make mypy happy!
        plan.derived_from = existing_plan.id

    if isinstance(plan, WorkflowFileCompositePlan):
        # NOTE: Chain or re-use sub-plans
        steps = []
        for step in plan.plans:
            potential_existing_step = calculate_derivatives(plan=step)
            steps.append(potential_existing_step)

        plan.plans = steps

    return plan


class StepCommandParser(nodevisitor):
    """A class to parse a workflow file step's command and figure out position of its arguments."""

    def __init__(self, step: Step):
        self.step: Step = step
        self.processed_parameters: List[Union[BasePath, BaseParameter]] = []
        self.command: str = ""

    def parse_command(self) -> None:
        """Parse the command and assign some properties (e.g. position) for parameters and the command."""
        self.processed_parameters = []

        try:
            # NOTE: Parse the command to an AST
            parsed_commands = bashlex.parse(self.step.command)
        except ParsingError as e:
            raise errors.ParseError(f"Cannot parse command {self.step.command}: {e}")

        if len(parsed_commands) > 1:
            raise errors.ParseError(f"Command must be a single line: {self.step.command}")

        parsed_command = parsed_commands[0]

        # NOTE: Process each token in the AST
        self.visit(parsed_command)

        # NOTE: Set step's command
        self.step.command = self.command

        unprocessed_nodes = [self.get_node_as_string(n) for n in parsed_command.parts if not n.processed]
        if unprocessed_nodes:
            nodes_str = "\n\t".join(unprocessed_nodes)
            communication.warn(
                f"The following command tokens weren't processed in step '{self.step.name}':\n\t{nodes_str}"
            )

        parameters_with_position = (
            p
            for p in itertools.chain(self.step.inputs, self.step.outputs, self.step.parameters)
            if p.position is not None
        )
        parameters = sorted(parameters_with_position, key=lambda p: p.position)  # type: ignore
        for index, parameter in enumerate(parameters, start=1):
            parameter.position = index

        unprocessed_parameters = [
            p.name or p.prefix or str(getattr(p, "value", "")) or str(getattr(p, "path", ""))
            for p in itertools.chain(self.step.inputs, self.step.outputs, self.step.parameters)
            if not p.implicit and p not in self.processed_parameters
        ]
        if unprocessed_parameters:
            parameters_str = "\n\t".join(unprocessed_parameters)
            communication.warn(
                f"The following inputs/outputs/parameters didn't appear in the command of step '{self.step.name}': "
                f"'{self.step.original_command}':"
                f"\n(set 'implicit' attribute for them to 'true' if this is intentional)\n\t{parameters_str}"
            )

    def visitnode(self, node):
        """Start of processing a single command token."""
        pass

    def get_node_as_string(self, node) -> str:
        """Return user-friendly error message for ``bashlex`` nodes."""
        return f"Node {node.kind}: {self.step.command[node.pos[0]:node.pos[1]]}"

    def visitcommand(self, node, parts):
        """Process a full command.

        NOTE: There is exactly one command node since we don't allow piping or multiple commands. Therefore, this method
        is called only once.
        """
        pass

    def visitredirect(self, node, input, type, output, heredoc):
        """Process a redirect."""
        pass

    @staticmethod
    def unescape_dollar_sign(word: str) -> str:
        """Unescape $ in the command."""
        pass

    def find_argument_by_name(self, name: str, collection=None) -> Optional[BaseParameter]:
        """Find an inputs/outputs/parameters with the given name."""
        pass

    def find_argument(
        self, prefix: Optional[str], value: str, search_outputs: bool, exclude_prefix: bool
    ) -> Optional[BaseParameter]:
        """Check the argument against inputs/outputs/parameters to find its type.

        Args:
            prefix(Optional[str]): Argument prefix.
            value(str): Argument value.
            search_outputs(bool): Whether to search outputs or not. When no part of a command hasn't found yet, we
                shouldn't search outputs.
            exclude_prefix(bool): Whether prefix must be excluded in search or not. When the command hasn't been fully
                found, the prefix might be part of the command and not the argument.

        Returns:
            Optional[BaseParameter]: An Input, Output, or Parameter instance if a match is found; None otherwise.
        """
        pass

    def find_parameter(self, prefix: Optional[str], value: str, exclude_prefix: bool) -> Optional[Parameter]:
        """Find a parameter based on its value and prefix; adjust parameter's prefix if needed."""
        return self.find_and_process_argument(
            cls=Parameter,
            collection=self.step.parameters,
            prefix=prefix,
            value=value,
            exclude_prefix=exclude_prefix,
            are_values_equal=lambda a, b: a == b,
        )

    def find_input(self, prefix: Optional[str], path: str, exclude_prefix: bool) -> Optional[BasePath]:
        """Search for a given path in inputs."""
        pass

    def find_output(self, prefix: Optional[str], path: str, exclude_prefix: bool) -> Optional[BasePath]:
        """Search for a given path in outputs."""
        pass

    @overload
    def find_and_process_argument(
        self,
        *,
        cls: Type[BaseParameterType],
        collection: Sequence[Parameter],
        prefix: Optional[str],
        value: str,
        exclude_prefix: bool,
        are_values_equal: Callable[[str, str], bool],
    ) -> Optional[Parameter]:
        ...

    @overload
    def find_and_process_argument(
        self,
        *,
        cls: Type[BaseParameterType],
        collection: Sequence[BasePath],
        prefix: Optional[str],
        value: str,
        exclude_prefix: bool,
        are_values_equal: Callable[[str, str], bool],
    ) -> Optional[BasePath]:
        ...

    def find_and_process_argument(
        self,
        *,
        cls: Type[BaseParameterType],
        collection: Sequence[Union[BasePath, Parameter]],
        prefix: Optional[str],
        value: str,
        exclude_prefix: bool,
        are_values_equal: Callable[[str, str], bool],
    ) -> Optional[Union[BasePath, Parameter]]:
        """Find the given input/output/parameter in the collection."""
        prefix = to_string(prefix, strip=True)
        value = to_string(value, strip=True)

        attribute = "value" if cls == Parameter else "path"

        # NOTE: Search for cases that prefix can be part of the command and not the argument
        if exclude_prefix:
            for parameter in collection:
                parameter_value = to_string(getattr(parameter, attribute), strip=True)

                if not parameter.prefix and are_values_equal(value, parameter_value):
                    return parameter
            return None

        has_equal = False
        new_prefix, new_value = "", ""
        if "=" in value and not prefix:
            has_equal = True
            new_prefix, new_value = value.split("=", maxsplit=1)
            new_prefix = new_prefix.strip()

        for parameter in collection:
            # NOTE: Process each parameter only once
            if parameter in self.processed_parameters:
                continue

            parameter_prefix = to_string(parameter.prefix, strip=True)
            parameter_value = to_string(getattr(parameter, attribute), strip=True)

            separator = "=" if prefix.endswith("=") else " "

            if prefix.strip(separator) == parameter_prefix.strip(separator) and are_values_equal(
                value, parameter_value
            ):
                if parameter.prefix:
                    # NOTE: Add a separator between prefix and value
                    parameter.prefix = parameter_prefix.strip(separator) + separator
                return parameter
            elif (
                has_equal and new_prefix == parameter_prefix.strip("=") and are_values_equal(new_value, parameter_value)
            ):
                if parameter.prefix:
                    # NOTE: Add a separator between prefix and value
                    parameter.prefix = parameter_prefix.strip("=") + "="
                return parameter

        # NOTE: Do this in a second loop since the previous comparisons have higher priority
        for parameter in collection:
            # NOTE: Process each parameter only once
            # NOTE: This only concerns parameters that have value but no prefix
            if parameter in self.processed_parameters or parameter.prefix:
                continue

            # NOTE: Use ``split`` to ignore multiple whitespaces in comparison
            parameter_value = to_string(getattr(parameter, attribute), strip=True).split()  # type: ignore
            if parameter_value == f"{prefix}{value}".split() or parameter_value == f"{prefix} {value}".split():
                return parameter

        return None
