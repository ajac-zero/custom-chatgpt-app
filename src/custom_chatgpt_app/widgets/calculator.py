from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from .common import Widget

COMPONENT_NAME = "calculator"
VERSION = "0.0.2"

JS = Path(f"ui/dist/{COMPONENT_NAME}.js").read_text()
CSS = Path(f"ui/dist/{COMPONENT_NAME}.css").read_text()

HTML = (
    f'<div id="{COMPONENT_NAME}-root"></div>'
    f"<style>{CSS}</style>"
    f'<script type="module">{JS}</script>'
)

SCHEMA = {
    "type": "object",
    "properties": {
        "value1": {
            "type": "number",
            "description": "The first number for the calculation",
        },
        "value2": {
            "type": "number",
            "description": "The second number for the calculation",
        },
        "operation": {
            "type": "string",
            "enum": ["add", "subtract", "multiply", "divide", "power", "modulo"],
            "description": "The mathematical operation to perform",
        },
    },
    "required": ["value1", "value2", "operation"],
    "additionalProperties": False,
}


class Input(BaseModel):
    value1: float = Field(description="The first number for the calculation")
    value2: float = Field(description="The second number for the calculation")
    operation: Literal["add", "subtract", "multiply", "divide", "power", "modulo"] = (
        Field(description="The mathematical operation to perform")
    )


class Output(BaseModel):
    result: float | None = Field(description="The result of the calculation")
    expression: str = Field(
        description="The mathematical expression that was evaluated"
    )
    error: str | None = Field(
        default=None, description="Error message if calculation failed"
    )


async def execute(input: Input) -> Output:
    """Execute the calculator operation based on the input values and operation type."""

    value1 = input.value1
    value2 = input.value2
    operation = input.operation

    try:
        # Determine the operation symbol and perform calculation
        if operation == "add":
            result = value1 + value2
            symbol = "+"
        elif operation == "subtract":
            result = value1 - value2
            symbol = "-"
        elif operation == "multiply":
            result = value1 * value2
            symbol = "×"
        elif operation == "divide":
            if value2 == 0:
                return Output(
                    result=None,
                    expression=f"{value1} ÷ {value2}",
                    error="Cannot divide by zero",
                )
            result = value1 / value2
            symbol = "÷"
        elif operation == "power":
            result = value1**value2
            symbol = "^"
        elif operation == "modulo":
            if value2 == 0:
                return Output(
                    result=None,
                    expression=f"{value1} % {value2}",
                    error="Cannot perform modulo with zero",
                )
            result = value1 % value2
            symbol = "%"
        else:
            return Output(
                result=None,
                expression=f"{value1} ? {value2}",
                error=f"Unsupported operation: {operation}",
            )

        # Format the expression string
        expression = f"{value1} {symbol} {value2} = {result}"

        return Output(result=result, expression=expression, error=None)

    except Exception as e:
        return Output(
            result=None,
            expression=f"{value1} ? {value2}",
            error=f"Calculation error: {str(e)}",
        )


calculator_widget = Widget[Input, Output](
    identifier=f"{COMPONENT_NAME}-{VERSION}",
    title="Perform mathematical calculations",
    template_uri=f"ui://widget/{COMPONENT_NAME}.html",
    invoking="Calculating...",
    invoked="Calculation complete!",
    html=HTML,
    response_text="Performed calculation!",
    _schema=SCHEMA,
    _input_model=Input,
    _execute=execute,
)
