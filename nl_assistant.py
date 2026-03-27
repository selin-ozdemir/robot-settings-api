"""
Natural language assistant for the Robot Settings API.

Usage:
    # Make sure the API is running first:
    #   uvicorn main:app --reload
    #
    # Then in a separate terminal:
    #   python nl_assistant.py

    Type commands in plain English, e.g.:
        "show all robots"
        "create a robot called Alpha with model R2"
        "turn off wifi for Alpha"
        "set speed to 80 for all robots"
        "reset Beta to default settings"
        "what are the current settings for Alpha?"
"""

import io
import json
import os
import sys
import httpx
import anthropic

# Force UTF-8 output on Windows so emoji/Unicode in Claude's responses don't crash
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# ── Config ────────────────────────────────────────────────────────────────────

API_BASE = "http://localhost:8000/api/v1"
MODEL = "claude-opus-4-6"

SYSTEM_PROMPT = """You are a helpful assistant that manages robot settings through a REST API.

When the user asks you to view or change robot settings, use the available tools to interact with the API.
Always confirm what you did after completing an action.
If a robot name is given but you need an ID, first call list_robots to find the matching robot.
Be concise and friendly."""

# ── HTTP helpers ──────────────────────────────────────────────────────────────

def _request(method: str, path: str, **kwargs) -> dict:
    try:
        r = httpx.request(method, f"{API_BASE}{path}", timeout=10, **kwargs)
        if r.status_code == 204:
            return {"status": "deleted"}
        return r.json()
    except httpx.ConnectError:
        return {"error": f"Could not connect to API at {API_BASE}. Is the server running?"}
    except Exception as e:
        return {"error": str(e)}

# ── Tool implementations ───────────────────────────────────────────────────────

def list_robots(name_filter: str | None = None) -> dict:
    params = {}
    if name_filter:
        params["name"] = name_filter
    return _request("GET", "/robots", params=params)


def get_robot(robot_id: str) -> dict:
    return _request("GET", f"/robots/{robot_id}")


def create_robot(name: str, model: str) -> dict:
    return _request("POST", "/robots", json={"name": name, "model": model})


def delete_robot(robot_id: str) -> dict:
    return _request("DELETE", f"/robots/{robot_id}")


def get_settings(robot_id: str) -> dict:
    return _request("GET", f"/robots/{robot_id}/settings")


def update_settings(robot_id: str, settings: dict) -> dict:
    return _request("PATCH", f"/robots/{robot_id}/settings", json=settings)


def reset_settings(robot_id: str) -> dict:
    return _request("POST", f"/robots/{robot_id}/settings/reset")


def bulk_update_settings(robot_ids: list[str], settings: dict) -> dict:
    return _request("PATCH", "/settings/bulk", json={"robot_ids": robot_ids, "settings": settings})


def bulk_reset_settings(robot_ids: list[str]) -> dict:
    return _request("POST", "/settings/bulk/reset", json={"robot_ids": robot_ids})

# ── Tool registry ─────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "list_robots",
        "description": "List all robots. Optionally filter by name.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name_filter": {
                    "type": "string",
                    "description": "Optional: partial name to filter by (case-insensitive)"
                }
            }
        }
    },
    {
        "name": "get_robot",
        "description": "Get details of a specific robot by its ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {"type": "string", "description": "The robot's UUID"}
            },
            "required": ["robot_id"]
        }
    },
    {
        "name": "create_robot",
        "description": "Create a new robot. Default settings are applied automatically.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Robot name"},
                "model": {"type": "string", "description": "Robot model (e.g. R2, X1)"}
            },
            "required": ["name", "model"]
        }
    },
    {
        "name": "delete_robot",
        "description": "Delete a robot and all its settings.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {"type": "string", "description": "The robot's UUID"}
            },
            "required": ["robot_id"]
        }
    },
    {
        "name": "get_settings",
        "description": "Get current settings for a robot.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {"type": "string", "description": "The robot's UUID"}
            },
            "required": ["robot_id"]
        }
    },
    {
        "name": "update_settings",
        "description": (
            "Update one or more settings for a robot. Only the fields you provide will change. "
            "Available fields: speed (0-100), mode ('autonomous'|'manual'|'idle'), "
            "language (BCP-47 code e.g. 'en-US'), volume (0-100), brightness (0-100), "
            "sleep_timeout (0-86400 seconds), wifi_enabled (true/false)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {"type": "string"},
                "settings": {
                    "type": "object",
                    "description": "Key-value pairs of settings to change",
                    "properties": {
                        "speed":         {"type": "number", "minimum": 0, "maximum": 100},
                        "mode":          {"type": "string", "enum": ["autonomous", "manual", "idle"]},
                        "language":      {"type": "string"},
                        "volume":        {"type": "integer", "minimum": 0, "maximum": 100},
                        "brightness":    {"type": "integer", "minimum": 0, "maximum": 100},
                        "sleep_timeout": {"type": "integer", "minimum": 0, "maximum": 86400},
                        "wifi_enabled":  {"type": "boolean"}
                    }
                }
            },
            "required": ["robot_id", "settings"]
        }
    },
    {
        "name": "reset_settings",
        "description": "Reset a robot's settings back to factory defaults.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_id": {"type": "string"}
            },
            "required": ["robot_id"]
        }
    },
    {
        "name": "bulk_update_settings",
        "description": "Apply the same settings patch to multiple robots at once.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of robot IDs to update"
                },
                "settings": {
                    "type": "object",
                    "description": "Settings fields to change",
                    "properties": {
                        "speed":         {"type": "number", "minimum": 0, "maximum": 100},
                        "mode":          {"type": "string", "enum": ["autonomous", "manual", "idle"]},
                        "language":      {"type": "string"},
                        "volume":        {"type": "integer", "minimum": 0, "maximum": 100},
                        "brightness":    {"type": "integer", "minimum": 0, "maximum": 100},
                        "sleep_timeout": {"type": "integer", "minimum": 0, "maximum": 86400},
                        "wifi_enabled":  {"type": "boolean"}
                    }
                }
            },
            "required": ["robot_ids", "settings"]
        }
    },
    {
        "name": "bulk_reset_settings",
        "description": "Reset settings to defaults for multiple robots at once.",
        "input_schema": {
            "type": "object",
            "properties": {
                "robot_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of robot IDs to reset"
                }
            },
            "required": ["robot_ids"]
        }
    }
]

TOOL_FUNCTIONS = {
    "list_robots":          lambda args: list_robots(args.get("name_filter")),
    "get_robot":            lambda args: get_robot(args["robot_id"]),
    "create_robot":         lambda args: create_robot(args["name"], args["model"]),
    "delete_robot":         lambda args: delete_robot(args["robot_id"]),
    "get_settings":         lambda args: get_settings(args["robot_id"]),
    "update_settings":      lambda args: update_settings(args["robot_id"], args["settings"]),
    "reset_settings":       lambda args: reset_settings(args["robot_id"]),
    "bulk_update_settings": lambda args: bulk_update_settings(args["robot_ids"], args["settings"]),
    "bulk_reset_settings":  lambda args: bulk_reset_settings(args["robot_ids"]),
}

# ── Agentic loop ──────────────────────────────────────────────────────────────

def run_turn(client: anthropic.Anthropic, messages: list) -> str:
    """Run one user turn through Claude, handling tool calls until done."""
    while True:
        with client.messages.stream(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
            thinking={"type": "adaptive"},
        ) as stream:
            # Stream text to the terminal as it arrives
            collected_text = []
            for event in stream:
                if (
                    event.type == "content_block_delta"
                    and event.delta.type == "text_delta"
                ):
                    print(event.delta.text, end="", flush=True)
                    collected_text.append(event.delta.text)

            response = stream.get_final_message()

        # Append assistant response to history
        messages.append({"role": "assistant", "content": response.content})

        # If Claude is done, we're finished
        if response.stop_reason == "end_turn":
            print()  # newline after streamed text
            return "".join(collected_text)

        # Otherwise handle tool calls
        tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
        if not tool_use_blocks:
            print()
            return "".join(collected_text)

        tool_results = []
        for tool_use in tool_use_blocks:
            fn = TOOL_FUNCTIONS.get(tool_use.name)
            if fn:
                print(f"\n  >> Calling {tool_use.name}({json.dumps(tool_use.input, separators=(',', ':'))})")
                result = fn(tool_use.input)
                print(f"  << {json.dumps(result, separators=(',', ':'))}\n")
            else:
                result = {"error": f"Unknown tool: {tool_use.name}"}

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tool_use.id,
                "content": json.dumps(result),
            })

        messages.append({"role": "user", "content": tool_results})

# ── Main REPL ─────────────────────────────────────────────────────────────────

def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)
    messages: list = []

    print("=" * 60)
    print("  Robot Settings Assistant")
    print("  Type your commands in plain English.")
    print("  Type 'quit' or press Ctrl+C to exit.")
    print("=" * 60)
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        print("\nAssistant: ", end="", flush=True)
        run_turn(client, messages)
        print()


if __name__ == "__main__":
    main()
