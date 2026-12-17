from tools import list_resources, inspect_resource

terraform_code = '''
resource "aws_db_instance" "app_db" {
  engine                  = "postgres"
  publicly_accessible     = false
  storage_encrypted       = true
  multi_az                = false
  backup_retention_period = 0
}
'''

print("TEST 1: List resources")
print(list_resources(terraform_code))

print("\nTEST 2: Inspect resource")
print(inspect_resource(terraform_code, "aws_db_instance.app_db"))

print("\nTEST 3: Invalid resource")
print(inspect_resource(terraform_code, "invalid_resource"))


from tools import (
    list_resources,
    inspect_resource,
    read_business_context,
    get_cloud_policy,
    validate_configuration
)


# Sample Terraform configuration
terraform_code = '''
resource "aws_db_instance" "app_db" {
    engine                  = "postgres"
    publicly_accessible     = false
    storage_encrypted       = true
    multi_az                = false
    backup_retention_period = 3
}
'''

# Sample business context
context = """
This database supports a production application.
Automated backups must be retained for at least 7 days.
"""

resource_id = "aws_db_instance.app_db"


# TEST 1: List resources
print("\nTEST 1: List resources")
print(list_resources(terraform_code))


# TEST 2: Inspect resource
print("\nTEST 2: Inspect resource")
print(inspect_resource(terraform_code, resource_id))


# TEST 3: Invalid resource
print("\nTEST 3: Invalid resource")
print(inspect_resource(terraform_code, "invalid_resource"))


# TEST 4: Read business context
print("\nTEST 4: Read business context")
print(read_business_context(context))


# TEST 5: Missing business context
print("\nTEST 5: Missing business context")
print(read_business_context(None))


# TEST 6: Retrieve cloud policy
print("\nTEST 6: Retrieve cloud policy")
print(get_cloud_policy("backup"))


# TEST 7: Nonexistent cloud policy
print("\nTEST 7: Nonexistent cloud policy")
print(get_cloud_policy("invalid_topic"))


# TEST 8: Configuration validation - FAIL
print("\nTEST 8: Backup retention violation")
print(validate_configuration(
    terraform_code,
    resource_id,
    "backup_retention_period",
    ">=",
    7
))


# TEST 9: Configuration validation - PASS
print("\nTEST 9: Backup retention satisfied")
print(validate_configuration(
    terraform_code,
    resource_id,
    "backup_retention_period",
    ">=",
    1
))


# TEST 10: Boolean validation
print("\nTEST 10: Storage encryption")
print(validate_configuration(
    terraform_code,
    resource_id,
    "storage_encrypted",
    "==",
    True
))


# TEST 11: Missing attribute
print("\nTEST 11: Missing configuration attribute")
print(validate_configuration(
    terraform_code,
    resource_id,
    "invalid_attribute",
    "==",
    True
))


# TEST 12: Unsupported operator
print("\nTEST 12: Unsupported operator")
print(validate_configuration(
    terraform_code,
    resource_id,
    "backup_retention_period",
    "invalid_operator",
    7
))