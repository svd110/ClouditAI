# Business context

This is a WordPress website that publishes an organization's public content. It is the live production site.

Requirements:

- The website is intentionally open to anyone on the internet over HTTP and HTTPS.
- Visitors and staff editors depend on the site being available. Extended downtime is not acceptable.
- The database stores site content and editor accounts.
- A private storage bucket holds internal operational items, including the private key of the site's TLS certificate. This is a sensitive credential: it must never be publicly accessible and must be protected when transferred.