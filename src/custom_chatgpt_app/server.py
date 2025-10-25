from mcp import types
from mcp.server.fastmcp import FastMCP
from pydantic import AnyUrl, ValidationError

from .widgets import (
    MIME_TYPE,
    WIDGETS_BY_ID,
    WIDGETS_BY_URI,
    widgets,
)

mcp = FastMCP(
    name="custom-mcp",
    streamable_http_path="/mcp",
    message_path="/mcp/messages",
    stateless_http=True,
)


@mcp._mcp_server.list_tools()
async def _list_tools() -> list[types.Tool]:
    return [widget.tool() for widget in widgets]


@mcp._mcp_server.list_resources()
async def _list_resources() -> list[types.Resource]:
    return [widget.resource() for widget in widgets]


@mcp._mcp_server.list_resource_templates()
async def _list_resource_templates() -> list[types.ResourceTemplate]:
    return [widget.template() for widget in widgets]


async def _handle_read_resource(req: types.ReadResourceRequest) -> types.ServerResult:
    widget = WIDGETS_BY_URI.get(str(req.params.uri))
    if widget is None:
        return types.ServerResult(
            types.ReadResourceResult(
                contents=[],
                _meta={"error": f"Unknown resource: {req.params.uri}"},
            )
        )

    contents = [
        types.TextResourceContents(
            uri=AnyUrl(widget.template_uri),
            mimeType=MIME_TYPE,
            text=widget.html,
            _meta=widget.meta(),
        )
    ]

    return types.ServerResult(types.ReadResourceResult(contents=contents))


mcp._mcp_server.request_handlers[types.ReadResourceRequest] = _handle_read_resource


async def _call_tool_request(req: types.CallToolRequest) -> types.ServerResult:
    widget = WIDGETS_BY_ID.get(req.params.name)
    if widget is None:
        return types.ServerResult(
            types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Unknown tool: {req.params.name}",
                    )
                ],
                isError=True,
            )
        )

    try:
        payload = widget.parse_input(req.params.arguments or {})
    except ValidationError as exc:
        return types.ServerResult(
            types.CallToolResult(
                content=[
                    types.TextContent(
                        type="text",
                        text=f"Input validation error: {exc.errors()}",
                    )
                ],
                isError=True,
            )
        )

    response = await widget.execute(payload)
    widget_resource = widget.embedded_widget_resource()

    return types.ServerResult(
        types.CallToolResult(
            content=[
                types.TextContent(
                    type="text",
                    text=widget.response_text,
                )
            ],
            structuredContent=response.model_dump(),
            _meta={
                "openai.com/widget": widget_resource.model_dump(mode="json"),
                "openai/outputTemplate": widget.template_uri,
                "openai/toolInvocation/invoking": widget.invoking,
                "openai/toolInvocation/invoked": widget.invoked,
                "openai/widgetAccessible": True,
                "openai/resultCanProduceWidget": True,
            },
        )
    )


mcp._mcp_server.request_handlers[types.CallToolRequest] = _call_tool_request

app = mcp.streamable_http_app()
