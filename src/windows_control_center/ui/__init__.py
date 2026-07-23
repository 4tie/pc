"""UI package for Windows Control Center.

All modules in this package import PySide6 and must only be used within
a Windows environment where Qt is available.  Non-Qt code (models, services)
lives in the ``ui/notifications/model.py``, ``ui/tasks/model.py``, and
``ui/navigation/controller.py`` siblings and may be imported freely.
"""

from __future__ import annotations
