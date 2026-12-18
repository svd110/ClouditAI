import json
from pathlib import Path

import streamlit as st
from agent import run_agent, MODEL
from tools import list_resources

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"


st.set_page_config(
    page_title="ClouditAI",
    page_icon="☁️",
    layout="wide"
)


#load test cases and policies
cases = json.loads(
    (DATA_DIR / "test_cases.json").read_text(encoding="utf-8")
)

policies = json.loads(
    (DATA_DIR / "policies.json").read_text(encoding="utf-8")
)["policies"]

policy_names = {
    p["policy_id"]: p["topic"] for p in policies
}


#displays an individual agent's response
def display_answer(answer):

    result = answer.get("result", "UNKNOWN")

    if result == "PASS":
        st.success("PASS")
    elif result == "FAIL":
        st.error("FAIL")
    else:
        st.warning("UNKNOWN")

    st.markdown("**Explanation**")
    st.write(answer.get("reason") or "No explanation returned.")

    st.markdown("**Evidence**")
    st.write(answer.get("evidence") or "No evidence returned.")

    st.markdown("**Recommendation**")
    st.write(
        answer.get("recommendation") or "No recommendation returned."
    )

    with st.expander("Agent Tool Calls"):

        trace = answer.get("trace", [])

        if trace:
            for i, step in enumerate(trace, start=1):
                st.write(f"{i}. {step['tool']}")

                st.json({
                    "arguments": step["args"],
                    "result": step["result"]
                })
        else:
            st.caption("No tool calls recorded.")


#infrastructure audit tab
def audit_tab():

    source = st.radio(
        "Configuration Source",
        ["Benchmark example", "Upload Terraform"],
        horizontal=True
    )

    #use an existing test case
    if source == "Benchmark example":

        case = st.selectbox(
            "Select a Test Case",
            cases,
            format_func=lambda c: (
                f"{c['test_id']} - {c['question']}"
            )
        )

        terraform_code = (
            DATA_DIR / "terraform" / case["terraform_file"]
        ).read_text(encoding="utf-8")

        resource_id = case["resource"]
        policy_id = case["policy_id"]
        question = case["question"]

        default_context = (
            DATA_DIR
            / "business_context"
            / case["business_context_file"]
        ).read_text(encoding="utf-8")

        context_key = f"context_{case['test_id']}"

        st.caption(f"Resource: {resource_id}")
        st.caption(
            f"Policy: {policy_id} - {policy_names[policy_id]}"
        )

    #upload a custom Terraform file
    else:

        uploaded = st.file_uploader(
            "Upload a Terraform File",
            type=["tf"]
        )

        if uploaded is None:
            return

        try:
            terraform_code = uploaded.getvalue().decode("utf-8-sig")
            resources = list_resources(terraform_code)

        except Exception as exc:
            st.error(f"Unable to read Terraform: {exc}")
            return

        if not resources:
            st.warning("No resource blocks were found.")
            return

        resource_id = st.selectbox(
            "Select a Resource",
            resources
        )

        policy_id = st.selectbox(
            "Select a Policy",
            list(policy_names),
            format_func=lambda p: f"{p} - {policy_names[p]}"
        )

        question = st.text_input(
            "Audit Question",
            value="Does this resource meet the selected policy?"
        )

        default_context = ""
        context_key = "custom_context"

    #display Terraform code
    with st.expander("View Terraform Configuration"):
        st.code(terraform_code, language="hcl")

    #business requirements input
    context = st.text_area(
        "Business and Functional Requirements",
        value=default_context,
        height=180,
        key=context_key
    )

    inputs = (
        terraform_code,
        resource_id,
        policy_id,
        question,
        context
    )

    #run both agents
    if st.button(
        "Run Both Agents",
        type="primary",
        disabled=not context.strip() or not question.strip()
    ):

        outcomes = {}

        modes = [
            ("Baseline", False),
            ("Context-aware", True)
        ]

        for label, use_context in modes:

            with st.spinner(f"Running {label} Agent..."):

                try:
                    outcomes[label] = run_agent(
                        terraform_code=terraform_code,
                        resource_id=resource_id,
                        policy_id=policy_id,
                        question=question,
                        context_text=context if use_context else None,
                        use_context=use_context
                    )

                except Exception as exc:
                    outcomes[label] = {
                        "result": "UNKNOWN",
                        "reason": (
                            f"Agent execution failed: "
                            f"{type(exc).__name__}: {exc}"
                        )
                    }

        st.session_state["audit_results"] = (
            inputs,
            outcomes
        )

    #display the two agent responses
    saved = st.session_state.get("audit_results")

    if saved is not None and saved[0] == inputs:

        st.subheader("Audit Comparison")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Baseline Agent")
            display_answer(saved[1]["Baseline"])

        with col2:
            st.markdown("### Context-Aware Agent")
            display_answer(saved[1]["Context-aware"])


#evaluation results tab
def results_tab():

    files = sorted(
        RESULTS_DIR.glob("run_*.json"),
        reverse=True
    )

    if not files:
        st.info("No saved results found. Run evaluate.py first.")
        return

    selected = st.selectbox(
        "Select an Experiment",
        files,
        format_func=lambda f: f.name
    )

    experiment = json.loads(
        selected.read_text(encoding="utf-8")
    )

    st.caption(f"Model: {experiment['model']}")

    subset = st.selectbox(
        "Policy Category",
        ["all", "context_dependent", "universal"]
    )

    baseline = experiment["summary"]["baseline"][subset]
    contextual = experiment["summary"]["context_aware"][subset]

    #summary metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Cases per Agent",
        baseline["total_cases"]
    )

    col2.metric(
        "Baseline Accuracy",
        f"{baseline['accuracy']:.1%}"
    )

    accuracy_change = (
        contextual["accuracy"] - baseline["accuracy"]
    ) * 100

    col3.metric(
        "Context-Aware Accuracy",
        f"{contextual['accuracy']:.1%}",
        delta=f"{accuracy_change:+.1f} pp"
    )

    #performance comparison
    st.subheader("Performance Metrics")

    labels = {
        "accuracy": "Accuracy",
        "decision_coverage": "Decision Coverage",
        "precision": "Precision",
        "recall": "Recall",
        "f1": "F1 Score"
    }

    metric_rows = []

    for key, label in labels.items():

        metric_rows.append({
            "Metric": label,
            "Baseline": f"{baseline[key]:.1%}",
            "Context-aware": f"{contextual[key]:.1%}"
        })

    st.table(metric_rows)

    st.caption(
        "Precision, recall and F1 use definitive decisions "
        "only. UNKNOWN reduces accuracy and decision coverage."
    )

    #confusion matrix
    st.subheader("Confusion Matrix Counts")

    confusion_rows = []

    for key in ["TP", "FP", "TN", "FN"]:

        confusion_rows.append({
            "Metric": key,
            "Baseline": baseline["confusion_matrix"][key],
            "Context-aware": contextual["confusion_matrix"][key]
        })

    confusion_rows.append({
        "Metric": "UNKNOWN",
        "Baseline": baseline["unknown"],
        "Context-aware": contextual["unknown"]
    })

    st.table(confusion_rows)

    #individual experiment results
    st.subheader("Individual Test Results")

    records = [
        r for r in experiment["records"]
        if subset == "all" or r["category"] == subset
    ]

    result_rows = []

    for r in records:

        result_rows.append({
            "Test": r["test_id"],
            "Agent": r["mode"],
            "Expected": r["expected"],
            "Predicted": r["predicted"],
            "Correct": r["correct"],
            "Reason": r["reason"]
        })

    st.dataframe(result_rows, hide_index=True)


#main application
st.title("ClouditAI")

st.caption(
    "Context-Aware AWS Infrastructure Auditing"
)

st.caption(
    f"Live audit model: {MODEL} | "
    "Static Terraform analysis only, no AWS deployment."
)

audit, results = st.tabs([
    "Infrastructure Audit",
    "Evaluation Results"
])

with audit:
    audit_tab()

with results:
    results_tab()