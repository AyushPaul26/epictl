import json
import os
import xml.etree.ElementTree as ET
import copy
import typer
from tabulate import tabulate
from typing import Annotated
import xml.etree.ElementTree as ET
from .constants import (
    HOME_DIR, MANIFEST_FILE, BOM_CONTEXT_HEADER, NOT_IN_MANIFEST, BPM_DIRECTIVE_KEYS, 
    INITIAL_BPM_UPDATE_CONFIG, BODY_PAYLOAD, BODY_CODE_FILE_PATH,
    CODE_VALIDATION_FUNCTION_DEFINITION, CWD
)

class EpiCtlMutators:
    def update(self, 
        entity_type: str, 
        entity_id: str, 
        entity_data: dict,
        force: bool = False
        #todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            entity_id: The UUID of the entity to update.
            entity_data: The data for the updated entity.
        Examples:
            epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled F --order 30
        """

        #get the manifest data to check if bpm exists in the system
        manifest_file_path = os.path.join(HOME_DIR, "manifest.json")
        if os.path.exists(manifest_file_path):
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
        else:
            raise Exception("No manifest file found, run 'epictl apply' to create one")

        #ensure bpm exists in the system
        if manifest_data["bpmConfig"]["DirectiveID"] is None:
            raise Exception("No directive ID found in the manifest file, run 'epictl apply' to create one")
        try: 
            bpm_data = self.describe("bpm", entity_id, manifest_data["bomId"])[1][0]
        except Exception as e:
            raise Exception(f"Error getting bpm data: {e}")
    
       # print(bpm_data)
       
        #check if we are updating the body, if yes get the body from the xml file or use the manifest body
        updated_body = False
        if entity_data.get("Body"):
            with open(entity_data["Body"], "r") as f:
                code = f.read() 
                validation_results = self.validate_code(entity_data["Body"])
                if validation_results["returnObj"]["diagnostics"]:
                    raise Exception(f"Code validation failed: {validation_results['returnObj']['diagnostics']}")
                updated_body = True

        #update the bpm data with the entity data
        new_bpm_data = copy.deepcopy(bpm_data)
        for key in entity_data:
            if entity_data[key] is not None:
                if key == "Body" and updated_body:
                    BODY_PAYLOAD["Nodes"][0]["Action"]["Code"] = code
                    new_bpm_data[key] = json.dumps(BODY_PAYLOAD)  
                else:
                    new_bpm_data[key] = entity_data[key]
        new_bpm_data["RowMod"] = "U"

        #update the bpm data with the entity data
        payload = {
                "ds": {
                    "BpMethod": [],
                    "BpDirective": [bpm_data, new_bpm_data],
                }
            }

        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload
        )
        if response.status_code != 200:
            raise Exception(f"Failed to update bpm: {response.status_code} {response.text}")


    def apply(
        self, 
        entity_type: str, 
        filename: str,
        bodyFile: str | None,
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            filename: The file to apply the entity from.
            bodyFile: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --bodyFile <body_code_file_path>
        """

        # check if the filename is a json file, if not add .json to the filename
        if filename.split(".")[-1] != "json":
            filename = filename + ".json"

        # get the manifest file path
        manifest_file_path = os.path.join(HOME_DIR, filename)

        # load the manifest data
        try: 
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
        except Exception as e:
            raise Exception(f"Error loading manifest file: {e}")

        if manifest_data.get("bomId") is None:
            raise Exception("BOM ID required in manifest file")

        #get both the bom and bpm data
        entity_data = self.describe("bom", manifest_data["bomId"])  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS


        #determine if manifest already has a corresponding bpm in the system
        is_created = False
        directive_name = manifest_data["bpmConfig"].get("Name", "")
        if len(directive_name) > 0: #if the directive name is not empty
            exists, bpm_to_update = self._bpm_name_exists(directive_name, manifest_data["bomId"])
            if exists:
                is_created = True
       
        if not is_created:
            #send api request to create a new bpm
            payload = {
                "bpMethodCode": entity_data[0][0]["BpMethodCode"],
                "directiveType": 1,
                "ds": entity_data[1],
                "source": entity_data[0][0]["Source"],
            }


            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetNewBpDirectiveEx",
                json=payload,
            )

            if response.status_code != 200:
                raise Exception(f"Failed to create new bpm: {response.status_code} {response.text}")


            #get the new bpm object from the response
            for bpm in response.json()["parameters"]["ds"]["BpDirective"]:
                if bpm["RowMod"] == "A":
                    new_bpm = bpm
                    break

            if new_bpm is None:
                raise Exception("New BPM is None: Failed to create new BPM")

            #update the initial bpm with the data from the initial bpm update config
            INITIAL_BPM_UPDATE_CONFIG["DirectiveID"] = new_bpm["DirectiveID"]
            payload = {
                "ds": {
                    "BpDirective": [INITIAL_BPM_UPDATE_CONFIG],
                    "BpMethod": [],
                }
            }


            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"First BPM Update Failed: {response.status_code} {response.text}")

            
            # get the bpm after the first update
            bpm_after_first_update = response.json()["parameters"]["ds"]["BpDirective"][0]

            #update the manifest with the data from the bpm after the first update
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
            manifest_data["bpmConfig"]["RowMod"] = "U"
        

            #create in order manifest to send to the second update
            manifest_in_order = {}
            validation_results = None
            for key in BPM_DIRECTIVE_KEYS:
                if key == "Body":
                    body_payload = copy.deepcopy(BODY_PAYLOAD)
                    if bodyFile: 
                        with open(bodyFile, "r") as f:
                            code = f.read()
                        validation_results = self.validate_code(bodyFile, bpm_id=bpm_after_first_update["DirectiveID"])
                        body_payload["Nodes"][0]["Action"]["Code"] = code
                        manifest_in_order[key] = json.dumps(body_payload)
                    else:
                        manifest_in_order[key] = json.dumps(body_payload)
                else: 
                    manifest_in_order[key] = manifest_data["bpmConfig"][key]

            if validation_results and validation_results["returnObj"]["diagnostics"]:
                typer.echo(tabulate(validation_results["returnObj"]["diagnostics"], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
                raise Exception("Code validation failed")


            #create the payload for the second update
            payload = {
                "ds": {
                    "BpMethod": [],
                    "BpDirective": [bpm_after_first_update, manifest_in_order],
                }
            }

            #send the second update 
            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"Second BPM Update Failed: {response.status_code} {response.text}")

            # get the bpm after the second update
            bpm_after_second_update = response.json()["parameters"]["ds"]["BpDirective"][0]

            # update manifest with fileds set by api call
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_second_update[key]
            
            # save the manifest to the file
            with open(manifest_file_path, "w") as f:
                json.dump(manifest_data, f, indent=2)

            #return the bpm after the second update
            return bpm_after_second_update

        #A bpm was alread created, updating the bpm with the manifest data
        manifest_data["bpmConfig"]["RowMod"] = "U"


        print(f"bpm_to_update: {json.dumps(bpm_to_update, indent=2)}")
        print(json.dumps(manifest_data["bpmConfig"], indent=2))

        new_bpm = copy.deepcopy(bpm_to_update)
        SKIP_KEYS = {"RowMod", "SysRevID", "SysRowID", "DirectiveID"}
        new_bpm["RowMod"] = "U"

        for key in manifest_data["bpmConfig"]:
            if key in SKIP_KEYS:
                continue
            new_bpm[key] = manifest_data["bpmConfig"][key]

        payload = {
            "ds": {
                "BpDirective": [bpm_to_update, new_bpm],
                "BpMethod": []
            }
        }

        print(f"payload: {json.dumps(payload, indent=2)}")
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload)

        if response.status_code != 200:
            raise Exception(f"Failed to update bpm: {response.status_code} {response.text}")

        #return the bpm after the update
        return response.json()["parameters"]["ds"]["BpDirective"][0]


    def delete(self, entity_type: str, entity_id: str, aux_id: str) -> None: 
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            entity_id: The UUID of the entity to delete.
        """
        #check if the entity exists in the system
        print(f"aux_id: {aux_id}")
        try: 
            bpm_data = self.describe("bom", aux_id)[1]["BpDirective"]
        except Exception as e:
            raise Exception(f"Error getting BOM data: {e}")

       #for bpm in bom_data["BpDirective"]:
        found = False
        for bpm in bpm_data:
            if bpm["DirectiveID"] == entity_id:
                found = True
                bpm_to_delete = bpm
                break

        if not found:
            raise Exception(f"BPM {entity_id} not found in BOM {aux_id}")

        #delete the bpm from the system
        modified_bpm_to_delete = copy.deepcopy(bpm_to_delete)
        modified_bpm_to_delete["RowMod"] = "D"
        payload = {
            "ds": {
                "BpDirective": [modified_bpm_to_delete, bpm_to_delete], 
                "BpMethod": []
            }
        }

        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload
        )

        if response.status_code != 200:
            raise Exception(f"Failed to delete bpm: {response.status_code} {response.text}")

        return response.json()


    def _bpm_name_exists(self, directive_name: str, entity_id: str) -> tuple[bool, dict | None]:
        """Check if the bpm name exists in the system.

        Args:
            directive_name: The name of the directive to check.
            entity_id: The UUID of the entity to check.
        """
        bpm_data = self.describe("bom", entity_id=entity_id)[1]["BpDirective"]
        for bpm in bpm_data:
            if bpm["Name"] == directive_name:
                return True, bpm
        return False, None
