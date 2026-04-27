#!/usr/bin/env python3
"""
YOUR FIRST LLM TOOL CALL — read top to bottom, run it, you're done.

WHAT IS TOOL USE?
  Normally, you ask an LLM a question and it answers from memory.
  Tool use lets the LLM call YOUR functions to get real data first.

  The loop is always 3 steps:
    1. You send a question + a list of tools the LLM can request.
    2. The LLM says "I need to run this function" instead of guessing.
    3. You run it, send the result back, the LLM writes the final answer.

IS THIS CLAUDE-ONLY?
  No. Tool use (also called "function calling") is universal across LLMs.
  Claude and OpenAI use slightly different field names but the same concept:

    Claude                        OpenAI
    ──────────────────────────    ──────────────────────────
    stop_reason = "tool_use"      finish_reason = "tool_calls"
    content[].type = "tool_use"   message.tool_calls[].function
    role = "tool_result"          role = "tool"

  The pattern you learn here works on both. Only the SDK calls change.

PREREQS:
  pip install anthropic
  export ANTHROPIC_API_KEY="sk-..."
  python tool_use_simple.py
"""

import anthropic


# ── STEP 0: YOUR FUNCTION ────────────────────────────────────────────────────
# This is a normal Python function. Nothing special about it.
# The LLM never runs it — YOUR code does. The LLM just asks for the result.

def add(a: int, b: int) -> int:
    return a + b


# ── STEP 1: DESCRIBE YOUR FUNCTION TO THE LLM ────────────────────────────────
# The LLM cannot read your Python code. You describe the function in JSON
# so it knows: what the tool does, when to use it, and what arguments to pass.
# The "description" field is how the LLM decides whether to call this tool.
# Write it like a contract: "Use this tool when the user asks for X."

# For tool description best practices: https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools

TOOLS = [
    {
        "name": "add",
        "description": "Use this tool when the user asks you to add two numbers.",
        "input_schema": {
            "type": "object",
            "properties": {
                "a": {"type": "integer", "description": "The first number."},
                "b": {"type": "integer", "description": "The second number."},
            },
            "required": ["a", "b"],
        },
    }
]


# ── STEP 2: THE TOOL USE LOOP ────────────────────────────────────────────────

client = anthropic.Anthropic()
# ^ Reads ANTHROPIC_API_KEY from your environment automatically.

USER_QUESTION = "What is 12 + 7?"

# --- FIRST CALL: ask the question, pass your tools ---
# The LLM reads the tool descriptions and decides whether it needs one.
# If yes, it responds with stop_reason="tool_use" — NOT a text answer yet.
first_response = client.messages.create(
    model="claude-opus-4-7",
    max_tokens=256,
    tools=TOOLS,
    messages=[{"role": "user", "content": USER_QUESTION}],
)

# The LLM stopped to request a tool call instead of answering.
# Pull out the tool_use block to see what it wants to run and with what args.
tool_block = next(b for b in first_response.content if b.type == "tool_use")
print(f"LLM requested: {tool_block.name}({tool_block.input})")

# --- RUN YOUR FUNCTION ---
# tool_block.input is a dict matching your input_schema: {"a": 12, "b": 7}
result = add(**tool_block.input)
print(f"Function returned: {result}")

# --- SECOND CALL: send the result back ---
# The API is stateless — it has no memory of the first call.
# You must resend everything: original question + LLM response + your result.
# The LLM uses all three to write the final answer.
final_response = client.messages.create(
    model="claude-opus-4-7",
    max_tokens=256,
    tools=TOOLS,
    messages=[
        {"role": "user",      "content": USER_QUESTION},
        {"role": "assistant", "content": first_response.content},
        {"role": "user",      "content": [
            {
                "type": "tool_result",
                "tool_use_id": tool_block.id,   # links result to the right tool call
                "content": str(result),
            }
        ]},
    ],
)

print("\nFinal answer:", final_response.content[0].text)
