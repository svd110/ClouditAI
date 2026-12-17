import hcl2
import json
from pathlib import Path

def parse_terraform(terraform_code):
    config = hcl2.loads(terraform_code)

    resources = {}

    for resource in config.get("resource", []):
        for resource_type, resource_instances in resource.items():
            for resource_name, resource_properties in resource_instances.items():
                resource_id = f"{resource_type}.{resource_name}"

                resources[resource_id] = {
                    "type": resource_type,
                    "properties": resource_properties
                }
    return resources

#tool 1 listing all the resources
def list_resources(terraform_code):
    resources = parse_terraform(terraform_code)
    return list(resources.keys())

#tool 2 inspecting a specific resource
def inspect_resource(terraform_code, resource_id):
    resources = parse_terraform(terraform_code)
    resource = resources.get(resource_id)

    if resource_id not in resources:
        return {"error": "Resource not found"}

    return{
        "resource": resource_id,
        "type": resource["type"],
        "attributes": resource["properties"]
    }


#tool 3 retreiving the business requirements
def read_business_context(context):
    if not context or not context.strip():
        return {
            "available": False,
            "message": "No business context provided"
        }
    return {
        "available": True,
        "context": context
    }


#tool 4 getting the cloud policies
def get_cloud_policy(query):
    policy_path = Path(__file__).parent / "data" / "policies.json"
    with open(policy_path, "r", encoding="utf-8") as file:
        policies = json.load(file)["policies"]
    q = query.lower()
    return [
        p for p in policies
        if q in f'{p["policy_id"]} {p["topic"]} {p["resource_type"]}'.lower()
    ]


#tool 5 validating the config attribute
def validate_configuration(terraform_code, resource_id, attribute, operator,
                           expected_value, default_if_missing=None):
    resource = inspect_resource(terraform_code, resource_id)

    if "error" in resource:
        return resource

    attributes = resource["attributes"]

    if attribute in attributes:
        actual_value = attributes[attribute]
    elif default_if_missing is not None:
        actual_value = default_if_missing
    else:
        return {
            "result": "UNKNOWN",
            "reason": "Attribute not found"
        }

    if type(actual_value) not in (bool, int, float, str):
        return {
            "result": "UNKNOWN",
            "reason": "Unsupported attribute value"
        }

    same_type = type(actual_value) == type(expected_value)

    numeric = (
        type(actual_value) in (int, float) and type(expected_value) in (int, float)
    )

    if not same_type and not numeric:
        return {
            "result": "UNKNOWN",
            "reason": "Incompatible value types"
        }

    if operator == "==":
        passed = actual_value == expected_value

    elif operator == "!=":
        passed = actual_value != expected_value

    elif operator == ">=" and numeric:
        passed = actual_value >= expected_value

    elif operator == "<=" and numeric:
        passed = actual_value <= expected_value

    else:
        return {
            "result": "UNKNOWN",
            "reason": "Unsupported comparison"
        }

    return {
        "resource": resource_id,
        "attribute": attribute,
        "actual_value": actual_value,
        "expected_value": expected_value,
        "operator": operator,
        "used_default": attribute not in attributes,
        "result": "PASS" if passed else "FAIL"
    }