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
"""Serializers for dataset tags list."""

from collections import OrderedDict
from typing import Callable, Dict


def tabular(tags):
    """Format dataset tags with a tabular output.

    Args:
        tags: Dataset tags.

    Returns:
        String of tags in tabular representation.
    """
    pass


def jsonld(tags):
    """Format dataset tags as JSON-LD.

    Args:
        tags: Dataset tags.

    Returns:
        String of tags in JSON-LD representation.
    """
    pass


DATASET_TAGS_FORMATS: Dict[str, Callable] = {
    "tabular": tabular,
    "json-ld": jsonld,
}
"""Valid formatting options."""
