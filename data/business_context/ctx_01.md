# Business context

Know Me is a consumer application, available as a mobile app and a web app, that sells paid premium subscriptions through the Apple App Store. This environment is the live production system used by paying customers.

Requirements:

- The API and web app must stay available. Outages directly affect paying subscribers.
- The database stores customer accounts and subscription records. It must never be reachable from the public internet.
- Users upload their own files to the app. These files are private to the user who uploaded them and must not be publicly accessible. No other copy of them exists, so they cannot be recovered if they are deleted or overwritten.
- The API stores these user uploads in the bucket defined as aws_s3_bucket.static. Despite its name, this bucket holds user uploaded files, not web assets.
- The web application is a set of static files that the deployment pipeline builds from source code on every release. They are hosted in a separate bucket, aws_s3_bucket.source, and served through CloudFront. They can be rebuilt from source at any time.
- The API is intentionally available to anyone on the internet over HTTPS, because the mobile and web apps call it directly.