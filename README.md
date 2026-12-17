# ClouditAI

## Project Overview

ClouditAI is a context-aware cloud infrastructure auditing agent developed for CSYE 7374: Agentic AI at Northeastern University.

The agent analyzes AWS infrastructure defined in Terraform files and evaluates whether configurations satisfy cloud security guidelines and application-specific business requirements.

The project investigates whether providing an AI agent with business and functional context improves the accuracy and relevance of infrastructure evaluations.

## Team Members

- Madison Van Buren
- Swati Sahai

## Research Question

Does providing business and functional context to an AI agent improve its ability to evaluate the appropriateness of cloud infrastructure configurations?

This is an evaluation question: given existing Terraform, does the agent judge it correctly? The project does not ask the agent to generate new infrastructure. However, every evaluation includes a recommendation, so the results also show whether context leads to more appropriate guidance for fixing configurations.

## Technology Stack

- Python
- OpenAI API (Chat Completions with function calling)
- Terraform (HCL)
- python-hcl2 (pinned to 7.3.1)
- python-dotenv
- Streamlit
- JSON
- Git and GitHub

## Project Structure

```text
ClouditAI/
│
├── data/
│   ├── terraform/            tf_01.tf ... tf_08.tf
│   ├── business_context/     ctx_01.md ... ctx_06.md
│   ├── policies.json
│   ├── test_cases.json
│   └── SOURCES.md
│
├── results/                  run_<timestamp>.json
│
├── agent.py
├── tools.py
├── test_tools.py
├── metrics.py
├── evaluate.py
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## File and Folder Descriptions

### agent.py

Contains the AI agent. It connects to the OpenAI API, describes the custom tools to the model, runs the tool calling loop, dispatches each tool request to the matching Python function, and returns a structured verdict. It supports two modes, with and without business context.

### tools.py

Contains the custom Python tools the agent uses to inspect Terraform, retrieve business requirements, look up policies, and check configuration values.

### test_tools.py

Contains tests for the custom tools: Terraform parsing, resource inspection, nonexistent resources, business context handling, policy lookup, and configuration validation.

### metrics.py

Computes the confusion matrix, accuracy, decision coverage, precision, recall, and F1 score for a set of results.

### evaluate.py

Runs every test case in both modes, compares each verdict with the expected label, computes metrics for all cases and for the context dependent and universal subsets, and saves the full results to `results/`.

### app.py

Contains the Streamlit frontend for uploading a Terraform configuration, entering business requirements, running an audit, and comparing evaluations with and without context.

### data/terraform/

Eight Terraform files taken from four public GitHub repositories, renamed neutrally and cleaned to remove anything that reveals the environment. See `data/SOURCES.md` for sources, licenses, and every change made.

### data/business_context/

Six short Markdown files describing what each system is for, whether it is production, and what data it holds. They are written as requirements, not as descriptions of the infrastructure.

### data/policies.json

Eleven evaluation policies derived from standard cloud frameworks. Each policy has an identifier, topic, resource type, description, applicability condition, machine readable check, and source.

### data/test_cases.json

The benchmark: 19 labeled test cases. Each identifies the Terraform file, the target resource, the policy, the business context file, the question, a category (universal or context dependent), the expected result, and a rationale for the label.

Expected results and rationales are never shown to the agent.

### data/SOURCES.md

Attribution for every Terraform file, its license status, the changes made to it, the basis of each business context file, and a record of the pilot run.

### results/

Saved experiment runs, including the model used, summary metrics, and the full trace of every tool call. Pilot runs are kept alongside the final run for reference.

## Agent Tools

| Tool | Description |
|---|---|
| list_resources | Lists AWS resources in a Terraform configuration. |
| inspect_resource | Retrieves all attributes of a specific resource. |
| read_business_context | Retrieves application-specific requirements. Not available to the baseline agent. |
| get_cloud_policy | Finds policies by policy ID, resource type, or keyword. |
| validate_configuration | Checks one simple attribute against an expected value, optionally using Terraform's default when the attribute is not set. |

The parse_terraform function is a helper that converts Terraform configurations into Python dictionaries.

## Agent Evaluation

The project compares two modes of the same agent.

### Baseline agent

Receives the Terraform configuration, the general cloud policies, and the inspection and validation tools. It does not receive application-specific business context.

### Context aware agent

Receives everything the baseline receives, plus the `read_business_context` tool.

Both modes use the same model, the same system prompt, the same settings, and the same loop. Access to business context is the only experimental variable.

## Expected Agent Output

```json
{
  "resource": "aws_db_instance.app_db",
  "policy_id": "RDS-03",
  "result": "FAIL",
  "reason": "The database backup requirement is not satisfied.",
  "evidence": "backup_retention_period = 0",
  "recommendation": "Configure seven days of backup retention."
}
```

Supported evaluation statuses:

- PASS: the policy applies and is satisfied, or the policy does not apply because its applicability condition is not met.
- FAIL: the policy applies and is violated.
- UNKNOWN: there is not enough information to decide.

## Evaluation Metrics

- Accuracy
- True positives, true negatives, false positives, false negatives
- Precision
- Recall
- F1 score
- Decision coverage

A positive result represents a configuration violation (FAIL). UNKNOWN responses are excluded from the confusion matrix but count as incorrect for accuracy and reduce decision coverage.

Metrics are reported for all cases, for context dependent cases, and for universal cases.

## Results

Final run: GPT-6 Luna, reasoning effort none, temperature 0, 19 test cases in each mode.

| Subset | Baseline accuracy | Context aware accuracy | Baseline decision coverage | Context aware decision coverage |
|---|---|---|---|---|
| All cases (19) | 0.263 | 1.000 | 0.316 | 1.000 |
| Context dependent (14) | 0.000 | 1.000 | 0.071 | 1.000 |
| Universal (5) | 1.000 | 1.000 | 1.000 | 1.000 |

Confusion matrices for all cases:

| Mode | TP | FP | TN | FN | UNKNOWN |
|---|---|---|---|---|---|
| Baseline | 4 | 0 | 1 | 1 | 13