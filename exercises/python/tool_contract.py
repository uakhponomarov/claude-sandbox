"""Learning task: design a tool contract for reliable agent tool use."""

import json

TOOL_NAME = "get_weather"

TOOL_DESCRIPTION = (
    "Return the current weather for a supported city. "
    "Use this tool only for requested current conditions, not forecasts."
)

TOOL_INPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "city": {
            "type": "string",
            "description": "City name, for example: Paris",
        },
    },
    "required": ["city"],
    "additionalProperties": False,
}


# TODO 1: Validate examples against TOOL_INPUT_SCHEMA.
# TODO 2: Add an enum of supported units and a unit description.
# TODO 3: Return a stable result structure with status and data fields.
# TODO 4: Write offline tests for valid input and ambiguous or disallowed input.
# TODO 5: Explain a tool-boundary case that should not call this tool.


def main() -> None:
    print(
        json.dumps(
            {
                "name": TOOL_NAME,
                "description": TOOL_DESCRIPTION,
                "input_schema": TOOL_INPUT_SCHEMA,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
