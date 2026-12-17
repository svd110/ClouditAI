# Business context

This is the staging environment for Know Me, a consumer subscription application. The development team uses it to test new versions of the API and web app before promoting them to production.

Requirements:

- No real customers use this environment. All data is test data and can be recreated at any time.
- Short outages are acceptable while new versions are tested.
- The database must still not be reachable from the public internet.