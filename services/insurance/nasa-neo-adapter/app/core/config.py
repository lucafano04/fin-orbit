import os

NASA_BASE_URL = os.environ.get("NASA_BASE_URL", "https://api.nasa.gov/neo/rest/v1")
NASA_FEED_URL = f"{NASA_BASE_URL}/feed"
NASA_API_KEY = os.environ.get("NASA_API_KEY", "")
UPSTREAM_TIMEOUT_SECONDS = float(os.environ.get("UPSTREAM_TIMEOUT_SECONDS", "10.0"))