import requests

from .config import EpiCtlConfig
from .queries import EpiCtlQueries
from .mutators import EpiCtlMutators
from .auth import EpiCtlAuth

class EpiCtlClient(EpiCtlConfig, EpiCtlQueries, EpiCtlMutators, EpiCtlAuth):

    def __init__(self) -> None:
        """
        Initialize the EpiCtl class.

        Config will take this form:

        {
            "active_config": "123e4567-e89b-12d3-a456-426614174000",
            "configs": [
                {
                    "id": "123e4567-e89b-12d3-a456-426614174000",
                    "base_url": "https://api.epictl.com",
                    "username": "admin",
                    "password": "password"
                    "api_key": "123e4567-e89b-12d3-a456-426614174000"
                },
                ...
            ]
        }
        """
        
        #load the configuration from the ~/.epictl.json file
        config = self.load_config()

        #extract the active config
        if config["active_config"] is None:
            return
        active_config_id = config["active_config"]

        #find the active config in the configs list
        self.config = next((c for c in config["configs"] if c["id"] == active_config_id), None)

        #create a session for connection pooling and cookie persistence
        self.session = requests.Session()
        self.session.auth = (self.config["username"], self.config["password"])
        # Epicor Cloud / REST v2: X-API-Key is required on every call.
        # Do NOT send API key as Bearer — Bearer must be an access token from
        # TokenResource.svc (Basic on token endpoint, or IdP/Entra per tenant).
        self.session.headers.update({
            "X-API-Key": self.config["api_key"],
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
