from .calculator import calculator_widget
from .common import MIME_TYPE
from .weather import weather_widget

__all__ = ["widgets", "MIME_TYPE", "WIDGETS_BY_ID", "WIDGETS_BY_URI"]

widgets = [
    calculator_widget,
    weather_widget,
]

WIDGETS_BY_ID = {widget.identifier: widget for widget in widgets}
WIDGETS_BY_URI = {widget.template_uri: widget for widget in widgets}
