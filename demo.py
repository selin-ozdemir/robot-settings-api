"""
Demo script for the Robot Settings Natural Language Assistant.

Starts the API server, seeds robots, then runs a series of
natural language queries to show the assistant in action.
"""

import json
import os
import sys
import time
import subprocess
import httpx
import anthropic

from nl_assistant import run_turn, SYSTEM_PROMPT, TOOLS, TOOL_FUNCTIONS

API_BASE = "http://localhost:8000/api/v1"

# ── Colours ───────────────────────────────────────────────────────────────────

RESET  = "\033[0m"
BOLD   = "\033[1m"
CYAN   = "\033[96m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
DIM    = "\033[2m"

def header(text: str):
    width = 60
    print(f"\n{BOLD}{CYAN}{'-' * width}{RESET}")
    print(f"{BOLD}{CYAN}  {text}{RESET}")
    print(f"{BOLD}{CYAN}{'-' * width}{RESET}\n")

def query_label(i: int, text: str):
    print(f"{BOLD}{GREEN}[Query {i}]{RESET} {YELLOW}{text}{RESET}")
    print(f"{DIM}{'-' * 50}{RESET}")
    print(f"{BOLD}Assistant:{RESET} ", end="", flush=True)

def separator():
    print(f"\n{DIM}{'.' * 60}{RESET}\n")

# ── Server management ─────────────────────────────────────────────────────────

def start_server() -> subprocess.Popen:
    python = sys.executable
    proc = subprocess.Popen(
        [python, "-m", "uvicorn", "main:app", "--port", "8000", "--log-level", "error"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # Wait until the server is ready
    for _ in range(20):
        time.sleep(0.5)
        try:
            httpx.get(f"{API_BASE}/robots", timeout=2)
            return proc
        except Exception:
            pass
    proc.terminate()
    raise RuntimeError("Server did not start in time.")

# ── Seed data ─────────────────────────────────────────────────────────────────

def seed_robots() -> list[dict]:
    robots = [
        {"name": "Alpha", "model": "R2-Series"},
        {"name": "Beta",  "model": "X1-Pro"},
        {"name": "Gamma", "model": "X1-Pro"},
    ]
    created = []
    for r in robots:
        res = httpx.post(f"{API_BASE}/robots", json=r, timeout=5)
        created.append(res.json())
    return created

# ── Demo queries ──────────────────────────────────────────────────────────────

QUERIES = [
    "Show me all the robots we have.",
    "What are the current settings for Alpha?",
    "Turn off wifi for Alpha and set its speed to 90.",
    "Put Beta and Gamma into autonomous mode and set their volume to 30.",
    "Reset Gamma back to its default settings.",
    "Give me a summary of the settings for all three robots.",
]

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable is not set.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    # 1. Start server
    header("Starting API server")
    print("  Launching uvicorn on http://localhost:8000 ...")
    server = start_server()
    print(f"  {GREEN}Server ready.{RESET}\n")

    try:
        # 2. Seed robots
        header("Seeding robots")
        robots = seed_robots()
        for r in robots:
            print(f"  {GREEN}[OK]{RESET} Created {BOLD}{r['name']}{RESET} ({r['model']})  id={DIM}{r['id']}{RESET}")

        # 3. Run demo queries (shared conversation — Claude remembers context)
        header("Natural Language Demo")
        messages: list = []

        for i, query in enumerate(QUERIES, start=1):
            separator()
            query_label(i, query)
            messages.append({"role": "user", "content": query})
            run_turn(client, messages)

        separator()
        header("Demo complete")

    finally:
        server.terminate()
        server.wait()
        print(f"  {DIM}Server stopped.{RESET}\n")


if __name__ == "__main__":
    main()
