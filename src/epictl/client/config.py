import os
import json
import uuid

from .constants import CONFIG_FILE_DEFAULT, CONFIG_FILE_PATH


class EpiCtlConfig:
    def load_config(self) -> dict:
        """Load the configuration from the ~/.epictl.json file.

        If the file does not exist, creates it with empty config
        (active_config: null, configs: []).
        """
        if not os.path.exists(CONFIG_FILE_PATH):
            with open(CONFIG_FILE_PATH, "w") as f:
                json.dump(CONFIG_FILE_DEFAULT, f, indent=2)
            return CONFIG_FILE_DEFAULT
        with open(CONFIG_FILE_PATH, "r") as f:
            return json.load(f)

    def upsert_config(self, new_config: dict) -> None:
        """Add a new config to the ~/.epictl.json file, or update an existing config.

        Args:
            new_config: The new configuration to upsert.
        """
        config = self.load_config()

        # generate a new id for the config
        if "id" not in new_config:
            new_config["id"] = str(uuid.uuid4())

        # find the config in the configs list
        existing_config = next(
            (c for c in config["configs"] if c["id"] == new_config["id"]), None
        )
        if existing_config:
            # update the existing config
            existing_config.update(new_config)
        else:
            # add the new configedbnbgkckvvkdikgcft

            config["configs"].append(new_config)

        # save the config to the file
        with open(CONFIG_FILE_PATH, "w") as f:
            json.dump(config, f, indent=2)

        # return success
        return (True, new_config["id"])

    def delete_config(self, config_id: str) -> bool:
        """Delete a config from the ~/.epictl.json file.

        Args:
            config_id: The ID of the config to delete.
        """
        # load the config from the file
        config = self.load_config()

        # ensure they are not trying to delete the active config
        if config["active_config"] == config_id:
            raise ValueError("Cannot delete the active config.")

        # ensure the config exists
        if config_id not in [c["id"] for c in config["configs"]]:
            raise ValueError(f"Config with ID {config_id} not found.")

        # remove the config from the configs list
        config["configs"] = [
            c for c in config["configs"] if c["id"] != config_id
        ]

        # save the config to the file
        with open(CONFIG_FILE_PATH, "w") as f:
            json.dump(config, f, indent=2)

        # return success
        return True

    def get_all_configs(self) -> list[dict]:
        """Get a config from the ~/.epictl.json file.

        Args:
            config_id: The ID of the config to get.
        """
        config = self.load_config()
        return config["configs"]

    def set_active_config(self, config_id: str) -> None:
        """Set the active config in the ~/.epictl.json file.

        Args:
            config_id: The ID of the config to set as active.
        """
        config = self.load_config()

        # ensure the entered uuid is valid
        if config_id not in [c["id"] for c in config["configs"]]:
            raise ValueError(f"Config with ID {config_id} not found.")

        # set the active config
        config["active_config"] = config_id
        with open(CONFIG_FILE_PATH, "w") as f:
            json.dump(config, f, indent=2)


class EpiCtlConfigClient(EpiCtlConfig):
    """Concrete client for ~/.epictl.json operations."""
