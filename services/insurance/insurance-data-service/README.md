# insurance-data-service

Data service of the insurance area (port 8102). It is the only one that uses the `insurance` database.

- `/cache/...`: ESA risk list and NASA close approaches already downloaded
- `/quotes`: quotes, they expire after 30 minutes
- `/policies`: policies created from a quote

Tables are created at startup. It needs `DATABASE_URL`.
