# Data sources

Terraform files in `terraform/` come from public GitHub repositories. Business context files in `business_context/` were written by the project team as requirements, based on each repository's README. Test case labels in `test_cases.json` were assigned by the team against `policies.json`.

| File | Source repository | Original path | License | Changes |
|---|---|---|---|---|
| tf_01.tf | https://github.com/knowmetools/km-api-deployment | terraform/application/rds-instance/main.tf | MIT | None |
| tf_02.tf | https://github.com/knowmetools/km-api-deployment | terraform/application/api/main.tf | MIT | None |
| tf_03.tf | https://github.com/knowmetools/km-api-deployment | terraform/application/cloudfront-dist/main.tf | MIT | None |
| tf_04.tf | https://github.com/knowmetools/km-api-deployment | terraform/application/api-cluster/main.tf | MIT | None |
| tf_05.tf | https://github.com/skeller88/aws-terraform-bootstrap | terraform/storage.tf | None stated | Removed environment tags; renamed prod_db_password to db_password |
| tf_06.tf | https://github.com/skeller88/aws-terraform-bootstrap | terraform/security_groups.tf | None stated | Removed environment tags |
| tf_07.tf | https://github.com/JayyShah/terraform-aws | main.tf | None stated | Extracted 7 resources relevant to the test cases; other resources referenced names that revealed the environment |
| tf_08.tf | https://github.com/safeer932/ecommerce-aws-devops | terraform/modules/rds/main.tf | None stated | Removed comments that stated environment intentions; resource configuration verified unchanged |

## Context provenance

| Context | Repository | Basis |
|---|---|---|
| ctx_01.md | km-api-deployment | README (production workspace, paid subscriptions, unrecoverable user uploads, private database; the README's migration section identifies aws_s3_bucket.static as the bucket storing user uploads). The requirement that uploads are private to each user is constructed by the team. Revised after the pilot run to state which bucket holds which data. |
| ctx_02.md | km-api-deployment | README (staging workspace used before promotion to production) |
| ctx_03.md | aws-terraform-bootstrap | README ("hello world" app built to learn Terraform on AWS) |
| ctx_04.md | terraform-aws | Constructed production scenario for a WordPress site; the source README describes a tutorial deployment |
| ctx_05.md | ecommerce-aws-devops | README (production e-commerce platform, 99.9% availability target) |
| ctx_06.md | ecommerce-aws-devops | Repository's dev environment folder |

## Pilot run

A pilot run on GPT-6 Luna revealed one ambiguous context (ctx_01 did not say which bucket held user uploads) and two local file errors (ctx_05.md missing and ctx_06.md containing the wrong text). These were corrected before the final experiment. Pilot results are kept in `results/` for reference.

Repositories marked "None stated" include no license file. They are used here for non-commercial academic research with attribution.