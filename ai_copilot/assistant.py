from ai_copilot.analytics_tools import (
    get_revenue_snapshot,
    get_unit_economics,
    get_retention_strategy
)

from ai_copilot.validation import (
    validate_revenue,
    validate_unit_economics,
    validate_retention,
    require_valid
)


TOOLS = {
    "get_revenue_snapshot": {
        "function": get_revenue_snapshot,
        "validator": validate_revenue,
        "parameters": {"month"}
    },
    "get_unit_economics": {
        "function": get_unit_economics,
        "validator": validate_unit_economics,
        "parameters": {"scenario"}
    },
    "get_retention_strategy": {
        "function": get_retention_strategy,
        "validator": validate_retention,
        "parameters": {"strategy"}
    }
}


def execute_tool(tool_name, arguments=None):
    if arguments is None:
        arguments = {}

    if tool_name not in TOOLS:
        raise ValueError(
            f"Unsupported tool: {tool_name}"
        )

    if not isinstance(arguments, dict):
        raise ValueError("Arguments must be a dictionary")

    tool = TOOLS[tool_name]

    unknown = set(arguments) - tool["parameters"]

    if unknown:
        raise ValueError(
            f"Unsupported parameters: {unknown}"
        )

    for value in arguments.values():
        if not isinstance(value, str):
            raise ValueError("Parameters must be strings")

    data = tool["function"](**arguments)

    checks = tool["validator"](data)

    require_valid(checks)

    return {
        "tool": tool_name,
        "data": data,
        "validation": {
            "status": "PASS",
            "checks_passed": len(checks)
        }
    }


# METRIC_DEFINITION_TOOL

from .knowledge_base import get_metric_definition

_original_execute_tool = execute_tool

TOOLS["get_metric_definition"] = {
    "function": get_metric_definition,
    "validator": None,
    "parameters": {"metric"}
}

def execute_tool(tool_name, arguments=None):
    if tool_name == "get_metric_definition":
        arguments = arguments or {}

        if set(arguments) != {"metric"}:
            raise ValueError("Expected exactly one metric argument")

        if not isinstance(arguments["metric"], str):
            raise ValueError("Metric must be a string")

        data = get_metric_definition(arguments["metric"])

        return {
            "tool": tool_name,
            "data": data,
            "validation": {
                "status": "REFERENCE",
                "checks_passed": 0
            }
        }

    return _original_execute_tool(tool_name, arguments)
