from collections.abc import Awaitable, Callable
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from mcp import types
from pydantic import AnyUrl, BaseModel

MIME_TYPE = "text/html+skybridge"


@dataclass(frozen=True)
class Widget[I: BaseModel, O: BaseModel]:
    identifier: str
    title: str
    template_uri: str
    invoking: str
    invoked: str
    html: str
    response_text: str
    _schema: dict[str, Any]
    _input_model: type[I]
    _execute: Callable[[I], Awaitable[O]]

    def parse_input(self, obj: dict[str, Any]) -> I:
        return self._input_model.model_validate(obj)

    async def execute(self, input: I) -> O:
        return await self._execute(input)

    def tool(self) -> types.Tool:
        return types.Tool(
            name=self.identifier,
            title=self.title,
            description=self.title,
            inputSchema=deepcopy(self._schema),
            _meta=self.meta(),
        )

    def resource(self) -> types.Resource:
        return types.Resource(
            name=self.title,
            title=self.title,
            uri=AnyUrl(self.template_uri),
            description=self.resource_description(),
            mimeType=MIME_TYPE,
            _meta=self.meta(),
        )

    def template(self) -> types.ResourceTemplate:
        return types.ResourceTemplate(
            name=self.title,
            title=self.title,
            uriTemplate=self.template_uri,
            description=self.resource_description(),
            mimeType=MIME_TYPE,
            _meta=self.meta(),
        )

    def meta(self):
        return {
            "openai/outputTemplate": self.template_uri,
            "openai/toolInvocation/invoking": self.invoking,
            "openai/toolInvocation/invoked": self.invoked,
            "openai/widgetAccessible": True,
            "openai/resultCanProduceWidget": True,
            "annotations": {
                "destructiveHint": False,
                "openWorldHint": False,
                "readOnlyHint": True,
            },
        }

    def resource_description(self) -> str:
        return f"{self.title} widget markup"

    def embedded_widget_resource(self) -> types.EmbeddedResource:
        return types.EmbeddedResource(
            type="resource",
            resource=types.TextResourceContents.model_construct(
                uri=AnyUrl(self.template_uri),
                mimeType=MIME_TYPE,
                text=self.html,
                title=self.title,
            ),
        )
