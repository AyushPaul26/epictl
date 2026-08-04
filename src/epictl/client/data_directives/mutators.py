from ...client import EpiCtlClientMutatorsInterface
import pathlib
from pathlib import Path
import json
import copy
import typer
from tabulate import tabulate
from .constants import (
    BPM_KEYS_TO_KEEP,
    BODY_PAYLOAD,
    NOT_IN_MANIFEST,
    BP_TABLE_METHOD_TEMPLATE,
    BP_TABLE_METHOD_TEMPLATE_KEYS,
    DATA_MANIFEST_FILE_NAME,
    DATA_MANIFEST_FILE_DEFAULT,
)
from .utils.mutators import (
    create_in_order_manifest,
    get_table_columns,
    set_init_manifest_data,
    get_code_from_body,
)
from .utils.queries import validate_code


class EpiCtlClientDataDirectivesMutators(EpiCtlClientMutatorsInterface):
    def __init__(self) -> None:
        super().__init__()

    def update(
        self,
        entity_type: str,
        manifest_file_path: pathlib.Path,
        manifest_data: dict,
        entity_data: list[dict],
        # todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            filename: The name of the manifest file to update.
        Examples:
            epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled F --order 30
        """

        # get the manifest data to check if bpm exists in the system
        if manifest_data["bpmConfig"]["DirectiveID"] is None:
            raise Exception(
                "No directive ID found in the manifest file, run 'epictl apply' to create one"
            )

        # the bpm is not in a manifest file, get it from the system
        old_bpm = None
        if not manifest_file_path.exists():
            try:
                old_bpm = self.describe(
                    entity_type=entity_type,
                    entity_id=manifest_data["bpmConfig"]["DirectiveID"],
                    parent_type=manifest_data["epictl"]["parent_type"],
                    parent_id=manifest_data["epictl"]["tableId"],
                )[1][0]
            except Exception as e:
                raise Exception(
                    f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for table {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['tableId']} in epicor. Error: {e}"
                )
        else:
            old_bpm = manifest_data["bpmConfig"]

        if old_bpm is None:
            raise Exception(
                f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for table {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['tableId']} in epicor."
            )

        # --------------------------------
        # Commented out for now, was blocking the creation of bpms made through init-manifest
        # --------------------------------

        # try:
        #     old_bpm = self.describe(
        #         entity_type=entity_type,
        #         entity_id=manifest_data["bpmConfig"]["DirectiveID"],
        #         parent_type=manifest_data["epictl"]["parent_type"],
        #         parent_id=manifest_data["epictl"]["tableId"],
        #     )[1][0]
        # except Exception as e:
        #     raise Exception(
        #         f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for table {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['tableId']} in epicor. Error: {e}"
        #     )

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
                bpm_data=old_bpm,
                session=self.session,
                base_url=self.config["base_url"],
                code=code,
                manifest_data=manifest_data,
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
        manifest_file_path: pathlib.Path,
        parent_type: str,
        bodyfile: pathlib.Path | None,
    ) -> tuple[dict | None, bool]:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            manifest_data: The manifest data.
            manifest_file_path: The path to the manifest file.
            parent_type: The type of the parent entity.
            bodyfile: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
        """

        # get both the bom and bpm data
        table_data = self.describe(
            "table", manifest_data["epictl"]["tableId"]
        )  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        # determine if manifest already has a corresponding bpm in the system
        is_created = True
        bpm_id = manifest_data["bpmConfig"].get("DirectiveID", "")
        # if bpm_id:  # if the bpm id is not empty
        #     try:
        #         self.describe(
        #             entity_type=entity_type,
        #             entity_id=bpm_id,
        #             parent_type=parent_type,
        #             parent_id=manifest_data["epictl"]["tableId"],
        #         )[1][0]
        #     except Exception as e:
        #         if "not found" in str(e):
        #             is_created = False  # if error, bpm has not been created yet
        #         else:
        #             raise Exception(f"Error getting bpm to update: {e}")
        try:
            self.describe(
                entity_type=entity_type,
                entity_id=bpm_id,
                parent_type=parent_type,
                parent_id=manifest_data["epictl"]["tableId"],
            )[1][0]
        except Exception as e:
            if "not found" in str(e):
                is_created = False  # if error, bpm has not been created yet
            else:
                raise Exception(f"Error getting bpm to update: {e}")

        if not is_created:
            new_bpm_method = copy.deepcopy(BP_TABLE_METHOD_TEMPLATE)
            for key in BP_TABLE_METHOD_TEMPLATE_KEYS:
                new_bpm_method[key] = table_data[1]["returnObj"]["BpMethod"][
                    0
                ][key]

            payload = {
                "bpMethodCode": table_data[0][0]["BpMethodCode"],
                "directiveType": 1,
                "ds": {
                    "BpArgument": table_data[1]["returnObj"]["BpArgument"],
                    "BpDirective": table_data[1]["returnObj"]["BpDirective"],
                    "BpMethod": [new_bpm_method],
                },
                "source": table_data[0][0]["Source"],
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

            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = new_bpm[key]

            # update the manifest with the data from the bpm
            manifest_in_order = create_in_order_manifest(
                bodyfile=bodyfile,
                bpm_after_first_update=new_bpm,
                manifest_data=manifest_data,
                session=self.session,
                base_url=self.config["base_url"],
            )

            payload = {
                "ds": {
                    "BpDirective": [manifest_in_order],
                    "BpMethod": [],
                }
            }

            table_after_update_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=payload,
            )

            if table_after_update_response.status_code != 200:
                raise Exception(
                    f"Table After Update Failed: {table_after_update_response.status_code} {table_after_update_response.text}"
                )

            # get the bpm after the second update
            bpm_after_second_update = table_after_update_response.json()[
                "parameters"
            ]["ds"]["BpDirective"][0]

            # update manifest with fileds set by api call and the columns of the table
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_second_update[key]

            columns, key_columns = get_table_columns(
                manifest_data["epictl"]["tableId"], self.describe
            )
            manifest_data["epictl"]["columns"] = columns
            manifest_data["epictl"]["keyColumns"] = key_columns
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
            parent_id=manifest_data["epictl"]["tableId"],
        )[1][0]

        new_bpm = copy.deepcopy(bpm_to_update)
        for key in manifest_data["bpmConfig"]:
            if key in BPM_KEYS_TO_KEEP:
                continue
            if key == "Body" and bodyfile:
                body_payload = copy.deepcopy(BODY_PAYLOAD)
                try:
                    code = (
                        Path.home() / bodyfile
                    ).read_text()  # expected that full bodyfile is provided
                except Exception as e:
                    raise Exception(
                        f"Could not read body file: {bodyfile}. Error: {e}"
                    )
                validation_results = validate_code(
                    bpm_data=bpm_to_update,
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

        # update the manifest file with the new bpm
        for key in new_bpm:
            manifest_data["bpmConfig"][key] = response.json()["parameters"][
                "ds"
            ]["BpDirective"][0][key]
        manifest_data["bpmConfig"]["RowMod"] = ""
        try:
            manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
        except Exception as e:
            raise Exception(
                f"Error writing manifest file for applying {entity_type}: {e}"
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
            manifest_file: The file path to the manifest file.

        Examples:
            epictl delete bpm --file manifest.json
        """
        try:
            bpm_data = self.describe(
                entity_type=entity_type,
                entity_id=manifest_data["bpmConfig"]["DirectiveID"],
                parent_type="table",
                parent_id=manifest_data["epictl"]["tableId"],
            )[1][0]
        except Exception as e:
            raise Exception(
                f"BPM {manifest_data['bpmConfig']['DirectiveID']} not found in table {manifest_data['epictl']['tableId']}: {e}"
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
            entity_type: The type of entity to initialize a manifest for.
        Returns:
            The initialized manifest. (path, success, duplicate)
        """

        table_data = self.describe("table", parent_id)
        # table data is a list of lists, [0] is the table data, [1] is the bpm data
        table = table_data[0][0]
        type_info = json.loads(
            table_data[1]["returnObj"]["BpArgument"][0]["TypeInfo"]
        )

        if not table:
            raise Exception(f"Table {parent_id} not found")

        # if a file is provided, use it
        if file:
            if file.is_dir():
                manifest_file_path = file / DATA_MANIFEST_FILE_NAME
            else:
                if file.suffix != ".json":
                    manifest_file_path = file.with_suffix(".json")
                else:
                    manifest_file_path = file

        # default to home directory if no file is provided
        if not file:
            manifest_file_path = Path.home() / DATA_MANIFEST_FILE_NAME

        if not manifest_file_path.exists():
            try:
                manifest_file_path.touch()
                new_bpm_manifest_data = set_init_manifest_data(
                    manifest_bpm_data=DATA_MANIFEST_FILE_DEFAULT,
                    table=table,
                    type_info=type_info,
                )
                manifest_file_path.write_text(
                    json.dumps(new_bpm_manifest_data, indent=2)
                )
                return (manifest_file_path, True, False)
            except Exception as e:
                raise Exception(f"Error creating new data manifest file: {e}")

        return (manifest_file_path, False, True)

    def clone_manifest(
        self,
        bpm_id: str,
        parent_id: str,
        manifest_file: Path | None = None,
        code_file: Path | None = None,
        for_extension: bool = False,
    ) -> tuple[pathlib.Path, list[str], str, bool, bool]:
        """Clone a manifest for an existing entity.

        Args:
            bpm_id: The ID of the BPM to create the manifest for (DirectiveID).
            parent_id: The identifier information of the parent entity (SysRowID).
        Returns:
            The manifest file path, code lines, success, duplicate
        """

        new_bpm = copy.deepcopy(DATA_MANIFEST_FILE_DEFAULT)

        try:
            bpm_data = self.describe(
                entity_type="bpm",
                entity_id=bpm_id,
                parent_type="table",
                parent_id=parent_id,
            )[1][0]
            table_data = self.describe(
                entity_type="table", entity_id=parent_id
            )

            type_info = json.loads(
                table_data[1]["returnObj"]["BpArgument"][0]["TypeInfo"]
            )

            # default to the cloned bpm's name in the current directory
            if manifest_file is None:
                manifest_file = Path.cwd() / f"{bpm_data['Name']}.json"

            manifest_file_parent = (
                manifest_file
                if manifest_file.is_dir()
                else manifest_file.parent
            )
            manifest_file_parent.mkdir(parents=True, exist_ok=True)

            if manifest_file.is_dir():
                manifest_file = manifest_file / f"{bpm_data['Name']}.json"

            if manifest_file.exists():
                return (manifest_file, [], bpm_data["Name"], False, True)

            new_bpm["bpmConfig"] = bpm_data
            new_bpm["epictl"]["tableId"] = parent_id
            new_bpm["epictl"]["columns"] = type_info["columns"]
            new_bpm["epictl"]["keyColumns"] = type_info["keyColumns"]
            manifest_file.write_text(json.dumps(new_bpm, indent=2))

            if code_file:
                code_lines = get_code_from_body(bpm_data["Body"], True)

            else:
                code_lines = get_code_from_body(
                    bpm_data["Body"], for_extension=for_extension
                )

            return (manifest_file, code_lines, bpm_data["Name"], True, False)

        except Exception as e:
            raise Exception(f"Error creating new table  manifest file: {e}")
