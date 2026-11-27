import os

ESA_BASE_URL = os.environ.get("ESA_BASE_URL", "https://neo.ssa.esa.int")
ESA_RISK_LIST_URL = f"{ESA_BASE_URL}/PSDB-portlet/download?file=esa_risk_list"
UPSTREAM_TIMEOUT_SECONDS = float(os.environ.get("UPSTREAM_TIMEOUT_SECONDS", "10.0"))