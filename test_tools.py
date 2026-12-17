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