"""
    This script is used to send control data to the Envoy server admin API for the GEN-11 test.
    It establishes a session with the Envoy server using TLS client authentication, creates
    control data for the test, and sends the controls to the server.
    
    GEN-11 Variable export limit (DER-G) is defined as a CSIP-AUS standard test in SA TS 5573:2025.
    The client is given four consecutive export limits as opModExpLimW controls, each one decreasing
    in value (100%, 40%, 25%, 0%). The precondition of the test is that the DER is exporting at the
    connection point at least 50% of its rated power. The client passes the acceptance criteria if
    the DER reduces its export to the level required at each test step.
    
"""
from datetime import datetime, timezone, timedelta
import requests
from requests.auth import HTTPBasicAuth
from urllib.parse import urljoin

# User specified parameters for the test
ACTIVE_POWER_RATING = 5000.0            # DER active power rating in Watts

# Test constants
CONTROL_DURATION = 300
EXPORT_LIMIT_CONTROL_NAME = "opModExpLimW"
DEFAULT_CONTROL_GROUP_ID = 1

control_schedule = [
    {
        EXPORT_LIMIT_CONTROL_NAME: float(ACTIVE_POWER_RATING)
    },
    {
        EXPORT_LIMIT_CONTROL_NAME: 0.4 * float(ACTIVE_POWER_RATING)
    },
    {
        EXPORT_LIMIT_CONTROL_NAME: 0.25 * float(ACTIVE_POWER_RATING)
    },
    {
        EXPORT_LIMIT_CONTROL_NAME: 0.0 * float(ACTIVE_POWER_RATING)
    },
]

def create_control_data(start_time, site_id):
    """ Create control data for the test. 
        Envoy API payload example:
            [{
                "site_id": 1,
                "calculation_log_id": None,
                "duration_seconds": 300,
                "start_time": "2026-01-12T00:10:00Z",
                "storage_target_active_watts": 700
            }]
    """
    # GEN-11 control data for sending to the Envoy server admin API. Each control will run consecutively,
    # the first one running immediately.
    control_data = [
        {
            "site_id": site_id,
            "calculation_log_id": None,
            "duration_seconds": CONTROL_DURATION,
            "start_time": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        {
            "site_id": site_id,
            "calculation_log_id": None,
            "duration_seconds": CONTROL_DURATION,
            "start_time": (start_time + timedelta(seconds=CONTROL_DURATION)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        {
            "site_id": site_id,
            "calculation_log_id": None,
            "duration_seconds": CONTROL_DURATION,
            "start_time": (start_time + timedelta(seconds=2*CONTROL_DURATION)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        {
            "site_id": site_id,
            "calculation_log_id": None,
            "duration_seconds": CONTROL_DURATION,
            "start_time": (start_time + timedelta(seconds=3*CONTROL_DURATION)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    ]

    return control_data

if __name__ == "__main__":
    # Establish a session with the Envoy server using TLS client authentication
    #
    base_url = "https://admin:8443/"
    session = requests.Session()
    session.verify = ".\\tls-termination\\test_certs\\testca.crt"
    session.cert = (
        ".\\tls-termination\\test_certs\\testaggregator.crt",
        ".\\tls-termination\\test_certs\\testaggregator-unencrypted.key"
    )
    session.headers.update({
        'Host': 'admin',
        'Content-Type': 'application/json'
    })
    session.auth = HTTPBasicAuth("admin", "password")

    site_id = 1
    start_time = datetime.now(timezone.utc).replace(microsecond=0)

    # Create control data for the GEN-11 test.
    #
    control_data = create_control_data(start_time, site_id)
    
    # Send the controls for the GEN-11 test.
    #
    r = session.post(
        url=urljoin(base_url, f"site_control_group/{DEFAULT_CONTROL_GROUP_ID}/controls"),
        json=control_data
    )
