import pathlib
from pathlib import Path
import json
import copy
import typer
from tabulate import tabulate

from ...client import EpiCtlClientMutatorsInterface
from .constants import (
    BPM_KEYS_TO_KEEP,
    BODY_PAYLOAD,
    NOT_IN_MANIFEST,
    METHOD_MANIFEST_FILE_NAME,
    METHOD_MANIFEST_FILE_DEFAULT,
)
from .utils.mutators import (
    get_initial_bom_bpm,
    get_bom_arguments,
    create_in_order_manifest,
    set_init_manifest_data,
    get_code_from_body,
)
from .utils.queries import validate_code


class EpiCtlClientMethodDirectivesMutators(EpiCtlClientMutatorsInterface):
    def update(
        self,
        entity_type: str,
        manifest_file_path: pathlib.Path,
        manifest_data: dict,
        entity_data: list[dict],
    ) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            manifest_file_path: The path to the manifest file to update.
            manifest_data: The manifest data.
            entity_data: The entity data to update.
        Examples:
            epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled F --order 30
        """

        # ensure bpm exists in the system and get parent id
        if manifest_data["bpmConfig"]["DirectiveID"] is None:
            raise Exception(
                "No directive ID found in the manifest file, run 'epictl apply' to create one"
            )

        # the bpm is not in a manifest file, get it from the system
        old_bpm = None
        if not manifest_file_path.exists():
            try:
                old_bpm = self.describe(
                    entity_type,
                    manifest_data["bpmConfig"]["DirectiveID"],
                    parent_type=manifest_data["epictl"]["parent_type"],
                    parent_id=manifest_data["epictl"]["bomId"],
                )[1][0]
            except Exception as e:
                raise Exception(
                    f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for bom {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['bomId']} in epicor. Error: {e}"
                )
        else:
            old_bpm = manifest_data["bpmConfig"]

        if old_bpm is None:
            raise Exception(
                f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for bom {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['bomId']} in epicor."
            )

        # check if we are updating the body, if yes get the body from the xml file or use the manifest body
        # assuming already have the bpm data we want to update and validate the code
        updated_body = False
        if entity_data.get("Body"):
            try:
                code = (Path.home() / entity_data["Body"]).read_text()
            except Exception as e:
                raise Exception(
                    f"Could not read body file: {entity_data['Body']}. Error: {e}"
                )
            validation_results = validate_code(
                bpm_data=manifest_data,
                session=self.session,
                base_url=self.config["base_url"],
                code=code,
            )
            if validation_results["returnObj"]["diagnostics"]:
                raise Exception(
                    f"Code validation failed: {validation_results['returnObj']['diagnostics']}"
                )
            updated_body = True

        # update the bpm data with the entity data
        body_payload = copy.deepcopy(BODY_PAYLOAD)
        new_bpm_data = copy.deepcopy(old_bpm)
        for key in entity_data:
            if entity_data[key] is not None:
                if key == "Body" and updated_body:
                    body_payload["Nodes"][0]["Action"]["Code"] = code
                    new_bpm_data[key] = json.dumps(body_payload)
                else:
                    new_bpm_data[key] = entity_data[key]

        # copy new data into manifest file and write to file
        for key in new_bpm_data:
            manifest_data["bpmConfig"][key] = new_bpm_data[key]
        manifest_data["bpmConfig"]["RowMod"] = ""

        try:
            manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
        except Exception as e:
            raise Exception(
                f"Error writing manifest file for updating {entity_type}: {e}"
            )

        return (manifest_data["bpmConfig"], True)

    def apply(
        self,
        entity_type: str,
        manifest_data: dict,
        manifest_file_path: Path,
        parent_type: str,
        bodyfile: Path | None,
    ) -> tuple[dict | None, bool]:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            manifest_data: The manifest data.
            manifest_file_path: The path to the manifest file.
            bodyfile: The file path to the body code file.
        Returns:
            The bpm data and whether the bpm was created.
        """
        # get both the bom and bpm data
        bom_data = self.describe(
            "bom", manifest_data["epictl"]["bomId"]
        )  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        # determine if manifest already has a corresponding bpm in the system
        is_created = True
        bpm_id = manifest_data["bpmConfig"].get("DirectiveID", "")
        # --------------------------------
        # Commented out for now, was blocking the creation of bpms made through init-manifest
        # since a bpm created though init-manifest doesnt have a DirectiveID yet
        # --------------------------------
        # if bpm_id:  # if the bpm id is not empty
        #     try:
        #         bpm = self.describe(
        #             entity_type=entity_type,
        #             entity_id=bpm_id,
        #             parent_type=parent_type,
        #             parent_id=manifest_data["epictl"]["bomId"],
        #         )
        #     except Exception as e:
        #         if "not found" in str(e):
        #             is_created = False  # if error, bpm has not been created yet
        #         else:
        #             raise Exception(f"Error getting bpm to update: {e}")
        try:
            self.describe(
                entity_type=entity_type,
                entity_id=bpm_id,
                parent_type=manifest_data["epictl"]["parent_type"],
                parent_id=manifest_data["epictl"]["bomId"],
            )
        except Exception as e:
            if "not found" in str(e):
                is_created = False  # if error, bpm has not been created yet
            else:
                raise Exception(f"Error getting bpm to update: {e}")

        if not is_created:
            # send api request to create a new bpm
            payload = {
                "bpMethodCode": bom_data[0][0]["BpMethodCode"],
                "directiveType": 1,
                "ds": bom_data[1],
                "source": bom_data[0][0]["Source"],
            }

            initial_bpm_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetNewBpDirectiveEx",
                json=payload,
            )
            if initial_bpm_response.status_code != 200:
                raise Exception(
                    f"Failed to create new bpm: {initial_bpm_response.status_code} {initial_bpm_response.text}"
                )

            # get the new bpm object from the response
            new_bpm = None
            for bpm in initial_bpm_response.json()["parameters"]["ds"][
                "BpDirective"
            ]:
                if bpm["RowMod"] == "A":
                    new_bpm = bpm
                    break

            if new_bpm is None:
                raise Exception("New BPM is None: Failed to create new BPM")

            first_update_response = get_initial_bom_bpm(
                new_bpm, self.session, self.config["base_url"]
            )

            # get the bpm after the first update
            bpm_after_first_update = first_update_response.json()[
                "parameters"
            ]["ds"]["BpDirective"][0]

            # update the manifest with the data from the bpm after the first update
            # This is where the body file is getting overridden with default body from epicor
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
            manifest_data["bpmConfig"]["RowMod"] = "U"
            # Arguments are required by validate_code before the second update
            manifest_data["epictl"]["arguments"] = get_bom_arguments(bom_data)

            # create in order manifest to send to the second update, (probably doesnt have to be in order actually)
            manifest_in_order = create_in_order_manifest(
                bodyfile=bodyfile,
                bpm_after_first_update=bpm_after_first_update,
                manifest_data=manifest_data,
                session=self.session,
                base_url=self.config["base_url"],
            )

            second_update_payload = {
                "ds": {
                    "BpDirective": [bpm_after_first_update, manifest_in_order],
                    "BpMethod": [],
                }
            }

            second_update_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=second_update_payload,
            )

            if second_update_response.status_code != 200:
                raise Exception(
                    f"Second BPM Update Failed: {second_update_response.status_code} {second_update_response.text}"
                )

            # get the bpm after the second update
            bpm_after_second_update = second_update_response.json()[
                "parameters"
            ]["ds"]["BpDirective"][0]

            # copy the new bpm data into the manifest
            manifest_data["bpmConfig"] = bpm_after_second_update
            manifest_data["epictl"]["parent_type"] = parent_type

            # save the manifest to the file
            try:
                manifest_file_path.write_text(
                    json.dumps(manifest_data, indent=2)
                )
            except Exception as e:
                raise Exception(
                    f"Error writing manifest file for applying {entity_type}: {e}"
                )

            return (bpm_after_second_update, True)

        # -----------------------------
        # Updating an existing bpm    |
        # ----------------------------
        bpm_to_update = self.describe(
            entity_type,
            manifest_data["bpmConfig"]["DirectiveID"],
            parent_type=manifest_data["epictl"]["parent_type"],
            parent_id=manifest_data["epictl"]["bomId"],
        )[1][0]

        new_bpm = copy.deepcopy(bpm_to_update)
        for key in manifest_data["bpmConfig"]:
            if key in BPM_KEYS_TO_KEEP:
                continue
            if key == "Body" and bodyfile:
                body_payload = copy.deepcopy(BODY_PAYLOAD)
                try:
                    code = (
                        bodyfile.read_text()
                    )  # expected that full bodyfile is provided
                except Exception as e:
                    raise Exception(
                        f"Could not read body file: {bodyfile}. Error: {e}"
                    )
                validation_results = validate_code(
                    bpm_data=manifest_data,
                    session=self.session,
                    base_url=self.config["base_url"],
                    code=code,
                )
                if validation_results["returnObj"]["diagnostics"]:
                    typer.echo(
                        tabulate(
                            validation_results["returnObj"]["diagnostics"],
                            headers="keys",
                            tablefmt="grid",
                            numalign="center",
                            stralign="left",
                            maxcolwidths=50,
                        )
                    )
                    raise Exception("Code validation failed")
                body_payload["Nodes"][0]["Action"]["Code"] = code
                new_bpm[key] = json.dumps(body_payload)
            else:
                new_bpm[key] = manifest_data["bpmConfig"][key]

        new_bpm["RowMod"] = "U"

        payload = {
            "ds": {
                "BpDirective": [bpm_to_update, new_bpm],
                "BpMethod": [],
            }
        }

        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload,
        )

        if response.status_code != 200:
            raise Exception(
                f"Failed to update bpm: {response.status_code} {response.text}"
            )

        # update the manifest file with the new bpm data
        for key in new_bpm:
            manifest_data["bpmConfig"][key] = response.json()["parameters"][
                "ds"
            ]["BpDirective"][0][key]
        manifest_data["bpmConfig"]["RowMod"] = ""

        try:
            manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
        except Exception as e:
            raise Exception(
                f"Error writing manifest file for updating {entity_type}: {e}"
            )

        # return the bpm after the update
        return (response.json()["parameters"]["ds"]["BpDirective"][0], True)

    def delete(
        self,
        entity_type: str,
        manifest_data: dict,
        manifest_file_path: pathlib.Path,
    ) -> bool:
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            manifest_data: The manifest data.
            manifest_file_path: The file path to the manifest file.

        Examples:
            epictl delete bpm --file manifest.json
        """
        # check if the entity exists in the system
        try:
            bpm_data = self.describe(
                entity_type=entity_type,
                entity_id=manifest_data["bpmConfig"]["DirectiveID"],
                parent_type="bom",
                parent_id=manifest_data["epictl"]["bomId"],
            )[1][0]
        except Exception as e:
            raise Exception(
                f"BPM {manifest_data['bpmConfig']['DirectiveID']} not found in bom {manifest_data['epictl']['bomId']}: {e}"
            )

        # delete the bpm from the system
        bpm_to_delete = copy.deepcopy(bpm_data)
        bpm_to_delete["RowMod"] = "D"
        payload = {
            "ds": {"BpDirective": [bpm_to_delete, bpm_data], "BpMethod": []}
        }

        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload,
        )

        if response.status_code != 200:
            raise Exception(
                f"Failed to delete bpm: {response.status_code} {response.text}"
            )

        return True

    def init_manifest(
        self, parent_id: str | None = None, file: Path | None = None
    ) -> tuple[pathlib.Path, bool, bool]:
        """Initialize a manifest for the given entity type.

        Args:
            file: The path to the manifest file.
        Returns:
            The initialized manifest. (path, success, duplicate)
        """

        bom_data = self.describe("bom", parent_id)
        bom = bom_data[0][0]

        if not bom:
            raise Exception(f"BOM {parent_id} not found")

        # if a file is provided, use it
        if file:
            if file.is_dir():
                manifest_file_path = file / METHOD_MANIFEST_FILE_NAME
            else:
                if file.suffix != ".json":
                    manifest_file_path = file.with_suffix(".json")
                else:
                    manifest_file_path = file

        # default to home directory if no file is provided
        # default is never used for vscode extension since file is always the manifest dir path
        if not file:
            manifest_file_path = Path.home() / METHOD_MANIFEST_FILE_NAME

        if not manifest_file_path.exists():
            try:
                manifest_file_path.touch()
                new_bpm_manifest_data = set_init_manifest_data(
                    manifest_bpm_data=METHOD_MANIFEST_FILE_DEFAULT,
                    bom=bom,
                    arguments=get_bom_arguments(bom_data),
                )
                manifest_file_path.write_text(
                    json.dumps(new_bpm_manifest_data, indent=2)
                )
                return (manifest_file_path, True, False)
            except Exception as e:
                raise Exception(
                    f"Error creating new method manifest file: {e}"
                )

        return (manifest_file_path, False, True)

    # might just become an "edit" command in the
    def clone_manifest(
        self,
        bpm_id: str,
        parent_id: str,
        manifest_file: Path | None = None,
        code_file: Path | None = None,
        for_extension: bool = False,
    ) -> tuple[pathlib.Path, list[str], str, bool, bool]:
        """Clone a manifest for an existing bpm.

        Args:
            bpm_id: The ID of the BPM to create the manifest for (DirectiveID).
            parent_id: The identifier information of the parent entity (SysRowID).
            manifest_file: The path to the manifest file.
            code_file: The path to the code file.
            for_extension: Whether to return the code for an extension.
        Returns:
            The manifest file path, code lines, success, duplicate
        """

        new_bpm = copy.deepcopy(METHOD_MANIFEST_FILE_DEFAULT)

        try:
            bom_data = self.describe("bom", parent_id)

            bpm_data = self.describe(
                entity_type="bpm",
                entity_id=bpm_id,
                parent_type="bom",
                parent_id=parent_id,
            )[1][0]

            # default to the cloned bpm's name in the current directory
            if manifest_file is None:
                manifest_file = Path.cwd() / f"{bpm_data['Name']}.json"

            # Ensure the path to `file` exists and create if necessary
            manifest_file_parent = (
                manifest_file
                if manifest_file.is_dir()
                else manifest_file.parent
            )
            manifest_file_parent.mkdir(parents=True, exist_ok=True)

            # Check if `file` is a folder, create manifest file in folder
            if manifest_file.is_dir():
                manifest_file = manifest_file / f"{bpm_data['Name']}.json"

            # check if the file already exists
            if manifest_file.exists():
                return (manifest_file, [], bpm_data["Name"], False, True)

            new_bpm["bpmConfig"] = bpm_data
            new_bpm["epictl"]["bomId"] = parent_id
            new_bpm["epictl"]["arguments"] = get_bom_arguments(bom_data)

            manifest_file.write_text(json.dumps(new_bpm, indent=2))

            if code_file:
                code_lines = get_code_from_body(bpm_data["Body"], True)

            else:
                code_lines = get_code_from_body(
                    bpm_data["Body"], for_extension=for_extension
                )

            return (manifest_file, code_lines, bpm_data["Name"], True, False)

        except Exception as e:
            raise Exception(f"Error creating new method manifest file: {e}")
