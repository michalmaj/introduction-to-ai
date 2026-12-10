"""Machine learning basics (module 7).

The service log with measurements (robots drawn from the diagnostics network of module
6), the technician's rules, and the examples of the lessons. Reference versions of the
algorithms the student writes live in ``introai.learning.reference``.

Lessons 7.4–7.7 use the submodules directly: ``stations`` (pick locations on the
warehouse map and walking distances), ``clustering`` (k-means starts and restarts),
``tree`` (decision trees, their printing and the technician's format), ``routes``
(delivery routes and their energy) and ``evolution`` (minutes lost, the linear repair
classifier and its softmax baseline).
"""

from introai.learning.robots import (
    FEATURES,
    LABELS,
    MEASUREMENTS_DIR,
    UNITS,
    measurements_test,
    measurements_train,
    read_measurements,
    sample_measurements,
    write_measurements,
)
from introai.learning.technician import (
    REPAIR_ORDER,
    Technician,
    Threshold,
    explain,
    observations_of,
    parse_technician,
    read_technician,
    technician,
    technician_label,
)

__all__ = [
    "FEATURES",
    "LABELS",
    "MEASUREMENTS_DIR",
    "REPAIR_ORDER",
    "UNITS",
    "Technician",
    "Threshold",
    "explain",
    "measurements_test",
    "measurements_train",
    "observations_of",
    "parse_technician",
    "read_measurements",
    "read_technician",
    "sample_measurements",
    "technician",
    "technician_label",
    "write_measurements",
]
