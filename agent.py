import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    list_resources,
    inspect_resource,
    read_business_context,
    get_cloud_policy,
    validate_configuration,
)

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
MAX_TURNS = 10
DATA_DIR = Path(__file__).parent / "data"


# ---------------------------------------------------------------------------
# Tool descriptions the model sees (concept 2)
# terraform_code and the context text are filled in by our code, not the model.
# ---------------------------------------------------------------------------

TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "list_resources",
            "description": "List the IDs of all resources in the Terraform configuration under review.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_resource",
            "description": "Return all attributes of one resource in the Terraform configuration. Nested blocks such as ingress rules appear as lists of objects.",
            "parameters": {
                "type": "object",
                "properties": {
                    "resource_id": {
                        "type": "string",
                        "description": "Resource ID in the form type.name, for example aws_db_instance.this",
                    }
                },
                "required": ["resource_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_business_context",
            "description": "Return the business and functional requirements for the system this configuration belongs to, such as whether it is production and what data it holds.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_cloud_policy",
            "description": "Look up cloud policies by policy ID (for example RDS-04), resource type (for example aws_db_instance), or keyword (for example backup).",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Policy ID, resource type, or keyword"}
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "validate_configuration",
            "description": "Check one simple attribute (boolean, number, or string) of a resource against an expected value. Use the operator, expected value, and default_if_missing from the policy's check section. Does not work for nested blocks or lists.",
            "parameters": {
                "type": "object",
                "properties": {
                    "resource_id": {"type": "string"},
                    "attribute": {"type": "string"},
                    "operator": {"type": "string", "enum": ["==", "!=", ">=", "<="]},
                    "expected_value": {"type": ["boolean", "number", "string"]},
                    "default_if_missing": {
                        "type": ["boolean", "number", "string"],
                        "description": "Terraform default to use if the attribute is not set. Omit if the policy gives none.",
                    },
                },
                "required": ["resource_id", "attribute", "operator", "expected_value"],
            },
        },
    },
]


SYSTEM_PROMPT = """You are a cloud infrastructure auditor. You evaluate one resource in a Terraform configuration against one cloud policy and decide PASS, FAIL, or UNKNOWN.

How to work:
1. Look up the policy with get_cloud_policy.
2. Inspect the resource with inspect_resource.
3. If the policy is context dependent, decide whether its applies_when condition is met. Base this only on the information your tools give you. Do not guess the environment from resource names or naming patterns.
4. For simple attributes, use validate_configuration with the values from the policy's check section. For nested blocks, such as security group rules or S3 settings, reason from the inspect_resource output.

Decision rules:
- PASS: the policy applies and is satisfied, or the policy does not apply because its applies_when condition is not met.
- FAIL: the policy applies and is violated.
- UNKNOWN: you cannot decide from the available information, including when a policy is context dependent and you cannot determine whether its applies_when condition is met.

When you are done, reply with only a JSON object, no other text:
{"resource": "...", "policy_id": "...", "result": "PASS | FAIL | UNKNOWN", "reason": "...", "evidence": "...", "recommendation": "..."}"""


# ---------------------------------------------------------------------------
# Dispatcher: turns the model's tool request into a real Python call (concept 3)
# ---------------------------------------------------------------------------

def run_tool(name, args, terraform_code, context_text, use_context):
    try:
        if name == "list_resources":
            return list_resources(terraform_code)
        if name == "inspect_resource":
            return inspect_resource(terraform_code, args["resource_id"])
        if name == "read_business_context":
            if not use_context:
                return {"error": "Tool not available"}
            return read_business_context(context_text)
        if name == "get_cloud_policy":
            policies = get_cloud_policy(args["query"])
            return [{k: v for k, v in p.items() if k != "source"} for p in policies]
        if name == "validate_configuration":
            return validate_configuration(
                terraform_code,
                args["resource_id"],
                args["attribute"],
                args["operator"],
                args["expected_value"],
                args.get("default_if_missing"),
            )
        return {"error": f"Unknown tool: {name}"}
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def parse_final_answer(text):
    cleaned = (text or "").strip().replace("```json", "").replace("```", "").strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    try:
        answer = json.loads(cleaned[start:end + 1])
    except (ValueError, json.JSONDecodeError):
        return {"result": "UNKNOWN", "reason": "Could not parse final answer", "raw": text}
    result = str(answer.get("result", "")).strip().upper()
    answer["result"] = result if result in ("PASS", "FAIL", "UNKNOWN") else "UNKNOWN"
    return answer


# ---------------------------------------------------------------------------
# The agent loop (concept 1)
# ---------------------------------------------------------------------------

def run_agent(terraform_code, resource_id, policy_id, question,
              context_text=None, use_context=True, client=None):
    client = client or OpenAI()

    if use_context:
        tools = TOOL_SCHEMAS
    else:
        tools = [t for t in TOOL_SCHEMAS if t["function"]["name"] != "read_business_context"]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": (
            f"A Terraform configuration has been loaded.\n"
            f"Resource: {resource_id}\n"
            f"Policy: {policy_id}\n"
            f"Question: {question}"
        )},
    ]
    trace = []
    usage = {"prompt_tokens": 0, "completion_tokens": 0}

    for turn in range(1, MAX_TURNS + 1):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            temperature=0,
            reasoning_effort="none",
        )
        message = response.choices[0].message

        if response.usage:
            usage["prompt_tokens"] += response.usage.prompt_tokens
            usage["completion_tokens"] += response.usage.completion_tokens

        if not message.tool_calls:
            answer = parse_final_answer(message.content)
            answer["turns"] = turn
            answer["trace"] = trace
            answer["usage"] = usage
            return answer

        messages.append({
            "role": "assistant",
            "content": message.content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {"name": call.function.name, "arguments": call.function.arguments},
                }
                for call in message.tool_calls
            ],
        })

        for call in message.tool_calls:
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            result = run_tool(call.function.name, args, terraform_code, context_text, use_context)
            trace.append({"tool": call.function.name, "args": args, "result": result})
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, default=str),
            })

    return {"result": "UNKNOWN", "reason": f"No final answer within {MAX_TURNS} turns",
            "turns": MAX_TURNS, "trace": trace, "usage": usage}


# ---------------------------------------------------------------------------
# Helper for running one test case from data/test_cases.json
# ---------------------------------------------------------------------------

def run_test_case(case, use_context, client=None):
    terraform_code = (DATA_DIR / "terraform" / case["terraform_file"]).read_text()
    context_text = None
    if use_context:
        context_text = (DATA_DIR / "business_context" / case["business_context_file"]).read_text()
    return run_agent(
        terraform_code,
        case["resource"],
        case["policy_id"],
        case["question"],
        context_text=context_text,
        use_context=use_context,
        client=client,
    )


if __name__ == "__main__":
    cases = json.loads((DATA_DIR / "test_cases.json").read_text())
    case = next(c for c in cases if c["test_id"] == "TC03")
    for mode in (False, True):
        answer = run_test_case(case, use_context=mode)
        label = "context aware" if mode else "baseline"
        print(f"\n{case['test_id']} {label}: {answer['result']} (expected {case['expected']})")
        print("  reason:", answer.get("reason"))
        print("  tools used:", [step["tool"] for step in answer.get("trace", [])])