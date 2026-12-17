# Business context

This is an online store where customers browse products, create accounts, place orders, and pay. This environment is the live production system serving real customers.

Requirements:

- The business targets 99.9% availability. Every outage means lost sales.
- The database stores customer accounts, orders, and order history. These are business records that cannot be recreated if lost.
- The store front is intentionally public, but the database must only be reachable from inside the application's network.