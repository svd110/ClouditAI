resource "aws_db_instance" "education" {
  identifier             = var.identifier
  instance_class         = var.instance_class
  allocated_storage      = var.allocated_storage
  engine                 = "mysql"
  engine_version         = "8.0"
  db_name                = var.db_name
  username               = var.user_name
  password               = var.db_password
  db_subnet_group_name   = aws_db_subnet_group.education.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  parameter_group_name   = aws_db_parameter_group.education.name

  publicly_accessible = var.publicly_accessible

  skip_final_snapshot = var.skip_final_snapshot

  backup_retention_period = var.backup_retention_period

  apply_immediately = var.apply_immediately

  storage_encrypted = true

  deletion_protection = false

}

resource "aws_db_parameter_group" "education" {
  name   = var.name_db_parameter_group
  family = "mysql8.0"

  parameter {
    name         = "character_set_server"
    value        = "utf8mb4"
    apply_method = "immediate"
  }

  parameter {
    name         = "character_set_client"
    value        = "utf8mb4"
    apply_method = "immediate"
  }

  parameter {
    name         = "wait_timeout"
    value        = "3600"
    apply_method = "immediate"
  }

  parameter {
    name         = "interactive_timeout"
    value        = "3600"
    apply_method = "immediate"
  }

  parameter {
    name         = "connect_timeout"
    value        = "30"
    apply_method = "immediate"
  }

  parameter {
    name         = "net_read_timeout"
    value        = "120"
    apply_method = "immediate"
  }

  parameter {
    name         = "net_write_timeout"
    value        = "120"
    apply_method = "immediate"
  }

  parameter {
    name         = "max_connections"
    value        = "100"
    apply_method = "immediate"
  }
}

resource "aws_db_subnet_group" "education" {
  name = var.aws_db_subnet_group_name

  subnet_ids = var.public_subnet_ids

  tags = {
    Name = "Education"
  }
}

resource "aws_security_group" "rds" {
  name        = "rds-sg"
  description = "Allow MySQL inbound traffic"
  vpc_id      = var.vpc_id

  ingress {
    description = "MySQL from VPC only"
    from_port   = 3306
    to_port     = 3306
    protocol    = "tcp"

    cidr_blocks = var.cidr_block

  }

  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = var.cidr_block
  }

  tags = {
    Name = "rds-sg"
  }
}