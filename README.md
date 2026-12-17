# ClouditAI
# ClouditAI

## Project Overview

ClouditAI is a context-aware cloud infrastructure auditing
agent developed for CSYE 7374: Agentic AI at Northeastern
University.

The agent analyzes AWS infrastructure defined in Terraform
files and evaluates whether configurations satisfy cloud
security guidelines and application-specific business
requirements.

The project investigates whether providing an AI agent with
business and functional context improves the accuracy and
relevance of infrastructure evaluations.

## Team Members

- Madison Van Buren
- Swati Sahai

## Research Question

Does providing business and functional context to an AI
agent improve its ability to evaluate the appropriateness
of cloud infrastructure configurations?

## Technology Stack

- Python
- OpenAI API
- Terraform (HCL)
- python-hcl2
- python-dotenv
- Streamlit
- JSON
- Git and GitHub

Checkov may be integrated as an additional static security
analysis tool if time permits.

## Project Structure

```text
ClouditAI/
│
├── data/
│   ├── terraform/
│   ├── business_context/
│   ├── policies.json
│   └── test_cases.json
│
├── results/
│
├── agent.py
├── tools.py
├── test_tools.py
├── evaluate.py
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## File and Folder Descriptions

### agent.py

Contains the main AI agent implementation.

Responsibilities:

- Connect to the OpenAI API.
- Register custom tools with the LLM.
- Manage the agent's tool-calling loop.
- Process tool requests and return tool results.
- Support evaluations with and without business context.
- Return structured infrastructure audit results.

### tools.py

Contains the custom Python tools used by the agent.

The tools allow the agent to retrieve infrastructure
information, access business requirements, retrieve cloud
policies, and verify configuration values.

### test_tools.py

Contains tests for the custom tools defined in tools.py.

Tests include:

- Terraform parsing and resource identification.
- Retrieving resource configuration attributes.
- Handling nonexistent resources.
- Additional tests as new tools are implemented.

### evaluate.py

Contains the automated evaluation framework.

Responsibilities:

- Load benchmark test cases.
- Run the agent without business context.
- Run the agent with business context.
- Compare results against expected outcomes.
- Calculate evaluation metrics.
- Save experimental results.

### app.py

Contains the Streamlit frontend.

The planned interface will allow users to:

- Upload a Terraform configuration.
- Enter business and functional requirements.
- Run an infrastructure audit.
- Compare evaluations with and without business context.
- View findings, supporting evidence, and recommendations.

### data/terraform/

Contains sample Terraform configuration files used for
agent development, demonstrations, and evaluation.

Configurations may include:

- AWS S3 buckets.
- AWS RDS databases.
- EC2 security groups.
- Database backup configurations.
- Database Multi-AZ configurations.

Publicly sourced configurations should include appropriate
source attribution and comply with their original licenses.

### data/business_context/

Contains Markdown files describing the intended purpose
and business requirements of infrastructure configurations.

Examples include:

- Development environments.
- Production applications.
- Private document storage.
- Public websites.

The same Terraform configuration may be evaluated against
multiple business contexts.

### data/policies.json

Contains cloud infrastructure evaluation guidelines and
project-defined policies.

Policies should include an identifier, topic, applicable
resource type, description, and source.

### data/test_cases.json

Contains the benchmark used to evaluate the agent.

Each test case should identify:

- A unique test ID.
- The Terraform configuration file.
- The associated business context file.
- The evaluation question.
- The expected result.

Expected results must not be accessible to the agent.

### results/

Stores generated experimental results, agent responses,
and evaluation metric comparisons.

### requirements.txt

Contains the Python dependencies required to run the project.

### .env.example

Provides a template for configuring the OpenAI API key.

### .gitignore

Prevents sensitive credentials, virtual environments,
Python cache files, and other unnecessary files from being
committed to GitHub.

## Agent Tools

| Tool | Description |
|---|---|
| list_resources | Lists AWS resources in a Terraform configuration. |
| inspect_resource | Retrieves the attributes of a specific resource. |
| read_business_context | Retrieves application-specific requirements. |
| get_cloud_policy | Retrieves relevant cloud evaluation guidelines. |
| validate_configuration | Programmatically verifies configuration values against requirements. |
| run_security_scan | Optional Checkov integration for static security analysis. |

The parse_terraform function is a helper function used to
convert Terraform configurations into Python dictionaries.

## Agent Evaluation

The project compares two execution modes of the same agent.

### Baseline Agent

Receives:

- Terraform configuration.
- General cloud policies.
- Infrastructure inspection and validation tools.

Does not receive application-specific business context.

### Context-Aware Agent

Receives:

- The same Terraform configuration.
- The same cloud policies.
- The same inspection and validation tools.
- Application-specific business requirements.

Both modes use the same LLM. Access to business context
is the primary experimental variable.

## Expected Agent Output

The agent will return structured results using the
following format:

```json
{
  "resource": "aws_db_instance.app_db",
  "result": "FAIL",
  "reason": "The database backup requirement is not satisfied.",
  "evidence": "backup_retention_period = 0",
  "recommendation": "Configure seven days of backup retention."
}
```

Supported evaluation statuses:

- PASS: The selected requirement is satisfied.
- FAIL: The selected requirement is violated.
- UNKNOWN: Insufficient information is available.

## Evaluation Metrics

The planned evaluation will use approximately 12 labeled
test cases and compare the following metrics:

- Accuracy
- True positives
- True negatives
- False positives
- False negatives
- Precision
- Recall
- F1 score
- Decision coverage

A positive result for metric calculations represents
a configuration violation.

UNKNOWN responses will be tracked separately rather than
automatically classified as false positives or false negatives.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd ClouditAI
```

### 2. Create a Python virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the OpenAI API key

Create a local .env file using the provided
.env.example template.

```env
OPENAI_API_KEY=your_api_key_here
```

Never commit the actual API key to GitHub.

## Running the Project

### Test the custom tools

```bash
python test_tools.py
```

This command currently tests Terraform resource
identification, resource inspection, and invalid
resource handling.

### Run the evaluation framework

```bash
python evaluate.py
```

This command will be available once the evaluation
framework and agent implementation are completed.

### Launch the frontend

```bash
streamlit run app.py
```

This command will be available once the Streamlit
frontend has been implemented.

## Project Scope and Limitations

ClouditAI performs static analysis of selected Terraform
configuration attributes.

The project does not:

- Deploy AWS infrastructure.
- Modify existing cloud resources.
- Require AWS credentials.
- Guarantee that deployed infrastructure is secure.
- Evaluate every possible Terraform resource.
- Resolve all Terraform modules or dynamic expressions.

The goal is to investigate context-aware agentic reasoning
and reliability within a controlled evaluation environment.