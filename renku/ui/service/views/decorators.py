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
"""Renku service view decorators."""
from functools import wraps

from flask import request
from marshmallow import ValidationError

from renku.ui.service.cache import cache
from renku.ui.service.errors import ProgramContentTypeError, UserAnonymousError
from renku.ui.service.serializers.headers import OptionalIdentityHeaders, RequiredIdentityHeaders
from renku.ui.service.views.error_handlers import handle_redis_except


def requires_identity(f):
    """Wrapper which indicates that route requires user identification."""

    @wraps(f)
    def decorated_function(*args, **kws):
        """Represents decorated function."""
        pass

    return decorated_function


def optional_identity(f):
    """Wrapper which indicates partial dependency on user identification."""

    @wraps(f)
    def decorated_function(*args, **kws):
        """Represents decorated function."""
        pass

    return decorated_function


@handle_redis_except
def requires_cache(f):
    """Wrapper which injects cache object into view."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function


def accepts_json(f):
    """Wrapper which ensures only JSON payload can be in request."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        """Represents decorated function."""
        pass

    return decorated_function
