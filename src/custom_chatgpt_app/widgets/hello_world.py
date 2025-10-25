from pathlib import Path

from pydantic import BaseModel

from .common import Widget

COMPONENT_NAME = "hello-world"
VERSION = "0.0.4"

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
        "person": {
            "type": "string",
            "description": "The person the user wants to say hello to",
        }
    },
    "required": ["person"],
    "additionalProperties": False,
}


class Input(BaseModel):
    person: str


class Output(BaseModel):
    message: str


async def execute(input: Input) -> Output:
    return Output(message=f"Hello, {input.person}!")


hello_world_widget = Widget[Input, Output](
    identifier=f"{COMPONENT_NAME}-{VERSION}",
    title="Show a 'Hello' message",
    template_uri=f"ui://widget/{COMPONENT_NAME}.html",
    invoking="Creating a message...",
    invoked="Created the message!",
    html=HTML,
    response_text="Rendered a message!",
    _schema=SCHEMA,
    _input_model=Input,
    _execute=execute,
)
