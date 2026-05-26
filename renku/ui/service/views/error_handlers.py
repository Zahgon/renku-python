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
"""Renku service error handlers."""

import re
from functools import wraps
from typing import cast

from jwt import ExpiredSignatureError, ImmatureSignatureError, InvalidIssuedAtError
from marshmallow import ValidationError
from redis import RedisError
from requests import RequestException

from renku.core.errors import (
    AuthenticationError,
    DatasetExistsError,
    DatasetImageError,
    DatasetNotFound,
    DockerfileUpdateError,
    GitCommandError,
    GitError,
    InvalidTemplateError,
    MetadataCorruptError,
    MigrationError,
    MigrationRequired,
    MinimumVersionError,
    ParameterError,
    ProjectNotFound,
    RenkuException,
    TemplateMissingReferenceError,
    TemplateUpdateError,
    UninitializedProject,
    WorkflowNotFoundError,
)
from renku.ui.service.errors import (
    IntermittentAuthenticationError,
    IntermittentDatasetExistsError,
    IntermittentFileNotExistsError,
    IntermittentProjectIdError,
    IntermittentProjectTemplateUnavailable,
    IntermittentRedisError,
    IntermittentSettingExistsError,
    IntermittentTimeoutError,
    IntermittentWorkflowNotFound,
    ProgramGitError,
    ProgramGraphCorruptError,
    ProgramInternalError,
    ProgramInvalidGenericFieldsError,
    ProgramProjectCorruptError,
    ProgramProjectCreationError,
    ProgramRenkuError,
    ProgramRepoUnknownError,
    ProgramUpdateProjectError,
    ServiceError,
    UserDatasetsMultipleImagesError,
    UserDatasetsNotFoundError,
    UserDatasetsUnlinkError,
    UserDatasetsUnreachableImageError,
    UserInvalidGenericFieldsError,
    UserMissingFieldError,
    UserNewerRenkuProjectError,
    UserNonRenkuProjectError,
    UserOutdatedProjectError,
    UserProjectCreationError,
    UserProjectMetadataCorruptError,
    UserProjectTemplateReferenceError,
    UserRepoBranchInvalidError,
    UserRepoNoAccessError,
    UserRepoUrlInvalidError,
    UserTemplateInvalidError,
)
from renku.ui.service.utils.squash import squash
from renku.ui.service.views import error_response


def handle_redis_except(f):
    """Wrapper which handles Redis exceptions."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_validation_except(f):
    """Wrapper which handles marshmallow `ValidationError`."""
    pass


def handle_jwt_except(f):
    """Wrapper which handles invalid JWT."""
    pass


def handle_renku_except(f):
    """Wrapper which handles `RenkuException`."""
    pass


def handle_git_except(f):
    """Wrapper which handles `RenkuException`."""
    pass


def handle_base_except(f):
    """Wrapper which handles base exceptions."""
    pass


def handle_common_except(f):
    """Handle common exceptions."""

    @wraps(f)
    def dec(*args, **kwargs):
        """Decorated function."""
        pass

    return dec


def handle_templates_read_errors(f):
    """Wrapper which handles reading templates errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


@handle_templates_read_errors
def handle_templates_create_errors(f):
    """Wrapper which handles template creating projects errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_project_write_errors(f):
    """Wrapper which handles writing project metadata errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_config_read_errors(f):
    """Wrapper which handles reading config errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


@handle_config_read_errors
def handle_config_write_errors(f):
    """Wrapper which handles setting config errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_datasets_write_errors(f):
    """Wrapper which handles datasets write errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_workflow_errors(f):
    """Wrapper which handles workflow errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_datasets_unlink_errors(f):
    """Wrapper which handles datasets unlink errors."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_migration_read_errors(f):
    """Wrapper which handles migrations read exceptions."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


@handle_migration_read_errors
def handle_migration_write_errors(f):
    """Wrapper which handles migrations write exceptions."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def handle_graph_errors(f):
    """Wrapper which handles graph exceptions."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def pretty_print_error(error: Exception):
    """Use error handlers to pretty print an exception."""

    @handle_common_except
    @handle_migration_read_errors
    def _fake_error_source():
        raise error

    response = _fake_error_source()
    return response.json["error"]
