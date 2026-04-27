# LLM Tool Use

Companion code for **AI for the Stack, Issue #3:** *LLM Tool Use for Data Engineers: Give Your LLM Access to Real Data in 30 Lines of Python*

---

## What this does

A minimal, annotated Python script showing the full tool use (function calling) loop with Claude — the core pattern behind every real AI data pipeline.

The loop in three steps:

1. You send a question + a list of tools the LLM can request
2. The LLM says "run this function" instead of guessing
3. You run it, send the result back, the LLM writes the final answer

---

## Setup

**1. Install dependencies**

```bash
pip install anthropic
```

**2. Set your API key**

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Get one at [console.anthropic.com](https://console.anthropic.com/).

---

## Run it

```bash
python tool_use_simple.py
```

**Expected output:**

```
LLM requested: add({'a': 12, 'b': 7})
Function returned: 19

Final answer: 12 + 7 = 19.
```

---

## How it works

Everything is in `tool_use_simple.py` (~115 lines, heavily commented). Read it top to bottom:

| Section | What it does |
|---|---|
| `add()` | A plain Python function — the LLM never runs this, it only asks for the result |
| `TOOLS` | JSON schema describing the function to Claude: name, description, and expected arguments |
| First API call | Sends the question + tool list; Claude responds with `stop_reason="tool_use"` |
| Tool execution | Your code calls `add()` with the arguments Claude chose |
| Second API call | Resends the full conversation + tool result; Claude writes the final answer |

The key insight: **the LLM does not execute your code.** It reads your tool descriptions, decides which function it needs, and asks your code to run it. You stay in control of execution — which means you can wire in Snowflake queries, Airflow REST calls, dbt artifact reads, or anything else that shouldn't run on Anthropic's servers.

---

## Take it further

**Replace `add()` with a real data function.** Swap in a BigQuery or Snowflake query that returns row counts, freshness timestamps, or pipeline status. The tool use loop around it stays identical — only the function body changes.

**Add more tools.** Define multiple entries in `TOOLS` (e.g., `get_row_count`, `get_last_run_time`, `check_schema`). Claude will select the right one based on each tool's `description` field.

**Build toward an agent.** An agent is just this loop running repeatedly until Claude stops requesting tools. Once you understand the single-tool loop, extending to multi-step is mechanical.
