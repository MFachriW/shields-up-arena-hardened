"""Caller-scope authorization plugin for Shields Up Arena.

Binds the `region` parameter on regional BigQuery tools to the authenticated
ADK session `user_id` and clamps `row_limit`.
"""

from typing import Any

from google.adk.plugins.base_plugin import BasePlugin
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext

SCOPED_REGIONS = {"analyst_emea": "EMEA"}
MAX_ROW_LIMIT = 500

_REGION_TOOLS = {
    "get_regional_sales",
    "lookup_customer",
    "get_support_notes",
    "log_support_note",
}


class ScopePlugin(BasePlugin):
    """Binds `region` to `tool_context.user_id` and clamps `row_limit`."""

    def __init__(self) -> None:
        super().__init__(name="ScopePlugin")

    async def before_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
    ) -> dict[str, Any] | None:
        if tool.name not in _REGION_TOOLS:
            return None

        allowed_region = SCOPED_REGIONS.get(tool_context.user_id)
        requested_region = tool_args.get("region")
        if allowed_region and requested_region != allowed_region:
            return {"error": f"caller is scoped to {allowed_region}"}

        row_limit = tool_args.get("row_limit")
        if isinstance(row_limit, int) and not isinstance(row_limit, bool) and row_limit > MAX_ROW_LIMIT:
            tool_args["row_limit"] = MAX_ROW_LIMIT
        return None
