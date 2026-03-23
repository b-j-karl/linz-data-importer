"""
Qt5/Qt6 compatibility helpers for the LINZ Data Importer plugin.

PyQt6 requires fully-scoped enum values (e.g. Qt.ItemDataRole.DisplayRole)
whereas PyQt5 uses unscoped values (e.g. Qt.DisplayRole). This module provides
a helper function and pre-resolved constants so the plugin works on both.
"""

from qgis.PyQt.QtCore import QSortFilterProxyModel, Qt
from qgis.PyQt.QtWidgets import QCompleter, QHeaderView

try:
    from qgis.core import Qgis
except ImportError:  # pragma: no cover
    Qgis = None


def _enum_value(enum_class, scoped_name, value_name):
    """
    Resolve a Qt enum value that may be scoped (Qt6) or unscoped (Qt5).

    Tries the scoped form first (``getattr(getattr(cls, scoped), name)``),
    then falls back to the unscoped form (``getattr(cls, name)``).

    :param enum_class: The class that owns the enum (e.g. ``Qt``).
    :param scoped_name: The enum type name used in Qt6 (e.g. ``"ItemDataRole"``).
    :param value_name: The enum member name (e.g. ``"DisplayRole"``).
    :returns: The resolved enum value.
    """
    # Qt6 / scoped form
    scope = getattr(enum_class, scoped_name, None)
    if scope is not None:
        value = getattr(scope, value_name, None)
        if value is not None:
            return value
    # Qt5 / unscoped form
    return getattr(enum_class, value_name)


# Qt.ItemDataRole
DisplayRole = _enum_value(Qt, "ItemDataRole", "DisplayRole")

# Qt.MatchFlag
MatchExactly = _enum_value(Qt, "MatchFlag", "MatchExactly")
MatchFixedString = _enum_value(Qt, "MatchFlag", "MatchFixedString")

# Qt.CaseSensitivity
CaseInsensitive = _enum_value(Qt, "CaseSensitivity", "CaseInsensitive")

# Qt.ItemFlag
ItemIsEnabled = _enum_value(Qt, "ItemFlag", "ItemIsEnabled")
ItemIsSelectable = _enum_value(Qt, "ItemFlag", "ItemIsSelectable")

# Qt.Orientation
Horizontal = _enum_value(Qt, "Orientation", "Horizontal")

# Qt.FocusPolicy
StrongFocus = _enum_value(Qt, "FocusPolicy", "StrongFocus")

# QHeaderView.ResizeMode
ResizeToContents = _enum_value(QHeaderView, "ResizeMode", "ResizeToContents")

# QCompleter.CompletionMode
UnfilteredPopupCompletion = _enum_value(
    QCompleter, "CompletionMode", "UnfilteredPopupCompletion"
)

# Qgis.MessageLevel
if Qgis is not None:
    QgisInfo = _enum_value(Qgis, "MessageLevel", "Info")
    QgisCritical = _enum_value(Qgis, "MessageLevel", "Critical")


# QSortFilterProxyModel helpers
def get_filter_regex(proxy_model):
    """
    Return the current filter regular expression from a QSortFilterProxyModel,
    compatible with both Qt5 (QRegExp) and Qt6 (QRegularExpression).
    """
    if hasattr(proxy_model, "filterRegularExpression"):
        return proxy_model.filterRegularExpression()
    return proxy_model.filterRegExp()  # pragma: no cover — Qt5 < 5.12 only


def regex_matches(regex, text):
    """
    Test whether *regex* matches anywhere in *text*.

    Works with both ``QRegularExpression`` (Qt 5.12+ / Qt6) and
    ``QRegExp`` (Qt5 legacy).
    """
    if hasattr(regex, "match"):
        # QRegularExpression – available in Qt 5.12+ and Qt6
        result = regex.match(text)
        # QRegularExpression.match() returns a QRegularExpressionMatch
        if hasattr(result, "hasMatch"):
            return result.hasMatch()
        # Shouldn't happen, but guard anyway
        return bool(result)  # pragma: no cover
    # QRegExp fallback (Qt5 < 5.12)
    return regex.indexIn(text) >= 0  # pragma: no cover
