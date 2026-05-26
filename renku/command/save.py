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
"""Renku save commands."""

from typing import List, Optional, Tuple

from pydantic import ConfigDict, validate_call

from renku.command.command_builder.command import Command
from renku.core import errors
from renku.core.lfs import track_paths_in_storage
from renku.domain_model.project_context import project_context


@validate_call(config=ConfigDict(arbitrary_types_allowed=True))
def _save_and_push(
    message: Optional[str] = None, remote: Optional[str] = None, paths: Optional[List[str]] = None
) -> Tuple[List[str], str]:
    """Save and push local changes.

    Args:
        message(Optional[str]): The commit message (Default value = None).
        remote(Optional[str]): The remote to push to (Default value = None).
        paths(Optional[List[str]]): The paths to include in the commit (Default value = None).

    Returns:
        Tuple[List[str], str]: Tuple of paths that were committed and branch that was pushed.
    """
    pass


def setup_credential_helper():
    """Setup git credential helper to ``cache`` if not set already."""
    pass


def save_and_push_command():
    """Command to save and push."""
    return Command().command(_save_and_push)
