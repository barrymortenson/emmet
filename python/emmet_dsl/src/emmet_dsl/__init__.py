# SPDX-License-Identifier: Apache-2.0
"""The DSL a model.py imports to emit an .mpd (plan section 08). v1: @model, Model and its calls (add, step, the
helpers, repeat, mirror, submodels, techniques, allow, Technic by holes, and placement by connection), part helpers,
Rot, import_ldraw, and parameters."""

__version__ = "0.1.0"

from .connect import Connector  # noqa: E402
from .core import Handle, Model, Rot, Submodel, model  # noqa: E402
from .errors import EmmetError  # noqa: E402
from .ldraw import import_ldraw  # noqa: E402
from .params import Color, Range, Step  # noqa: E402
from .parts import Brick, Plate, Slope, Tile  # noqa: E402
from .technic import Hole  # noqa: E402

__all__ = [
    "Brick",
    "Color",
    "Connector",
    "EmmetError",
    "Handle",
    "Hole",
    "Model",
    "Plate",
    "Range",
    "Rot",
    "Slope",
    "Step",
    "Submodel",
    "Tile",
    "import_ldraw",
    "model",
    "__version__",
]
