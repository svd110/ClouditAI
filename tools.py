import hcl2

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