import json
import os
import xml.etree.ElementTree as ET
import copy
import typer
from tabulate import tabulate
from typing import Annotated
import xml.etree.ElementTree as ET
from .utils.mutators import create_in_order_manifest, get_initial_bom_bpm
from .utils.queries import validate_code
from .constants import (
    HOME_DIR,
    CWD,
    CODE_VALIDATION_FUNCTION_DEFINITION,

    BODY_PAYLOAD,
    BODY_CODE_FILE_PATH,

    BOM_CONTEXT_HEADER,
    NOT_IN_MANIFEST,

    BPM_DIRECTIVE_KEYS,

    INITIAL_BPM_BOM_UPDATE_CONFIG,
    INITIAL_BPM_BOM_UPDATE_CONFIG_KEYS,

    INITIAL_BPM_TABLE_UPDATE_CONFIG,
    INITIAL_BPM_TABLE_UPDATE_CONFIG_KEYS,

    BP_TABLE_METHOD_TEMPLATE,
    BP_TABLE_METHOD_TEMPLATE_KEYS,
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
                validation_results = validate_code(entity_data["Body"], session=self.session, base_url=self.config['base_url'], describe_fn=self.describe, bpm_id=bpm_data["DirectiveID"])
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
        parent_type: str | None,
        filename: str,
        body_file: str | None,
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            filename: The file to apply the entity from.
            body_file: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --body_file <body_code_file_path>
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

        parent_id = "bomId" if parent_type == "bom" else "tableId"
        if manifest_data.get(parent_id) is None:
            raise Exception(f"{parent_id} required in manifest file")

        # print(f"{parent_id}: {manifest_data[parent_id]}")
        #get both the bom and bpm data
        entity_data = self.describe(parent_type, manifest_data[parent_id])  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        #determine if manifest already has a corresponding bpm in the system
        is_created = False
        directive_name = manifest_data["bpmConfig"].get("Name", "")
        if len(directive_name) > 0: #if the directive name is not empty
            exists, bpm_to_update = self._bpm_name_exists(directive_name, entity_data[1]["returnObj"]["BpDirective"])
            if exists:
                is_created = True

       
        if not is_created:
            #send api request to create a new bpm
            if entity_type != "table" and parent_type != "table":
                payload = {
                    "bpMethodCode": entity_data[0][0]["BpMethodCode"],
                    "directiveType": 1,
                    "ds": entity_data[1],
                    "source": entity_data[0][0]["Source"],
                }
            else: 
                new_bpm_method = copy.deepcopy(BP_TABLE_METHOD_TEMPLATE)
                for key in BP_TABLE_METHOD_TEMPLATE_KEYS:
                    new_bpm_method[key] = entity_data[1]["returnObj"]["BpMethod"][0][key]

                payload = {
                    "bpMethodCode": entity_data[0][0]["BpMethodCode"],
                    "directiveType": 1,
                    "ds": {
                        "BpArgument": entity_data[1]["returnObj"]["BpArgument"],
                        "BpDirective": entity_data[1]["returnObj"]["BpDirective"],
                        "BpMethod": [new_bpm_method],
                    },
                    "source": entity_data[0][0]["Source"]
                }

            
            initial_bpm_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetNewBpDirectiveEx",
                json=payload,
            )

            if initial_bpm_response.status_code != 200:
                raise Exception(f"Failed to create new bpm: {response.status_code} {response.text}")

            #print(f"response: {json.dumps(response.json(), indent=2)}")
            
            #get the new bpm object from the response
            for bpm in initial_bpm_response.json()["parameters"]["ds"]["BpDirective"]:
                if bpm["RowMod"] == "A":
                    new_bpm = bpm
                    break

            if new_bpm is None:
                raise Exception("New BPM is None: Failed to create new BPM")
            print("NEW BPM")
            print(json.dumps(new_bpm, indent=2))

            #if the entity is a bom, handle separate from the table
            if entity_type != "table" and parent_type != "table":
                first_update_response = get_initial_bom_bpm(new_bpm, self.session, self.config['base_url'])

                # get the bpm after the first update
                bpm_after_first_update = first_update_response.json()["parameters"]["ds"]["BpDirective"][0]
                print("BPM AFTER FIRST UPDATE")
                print(json.dumps(bpm_after_first_update, indent=2))

            #update the manifest with the data from the bpm after the first update

                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
                manifest_data["bpmConfig"]["RowMod"] = "U"
                print("MANIFEST AFTER FIRST UPDATE")
                print(json.dumps(manifest_data["bpmConfig"], indent=2))

            
            print("ENTITY TYPE")
            print(entity_type)
        

            #create in order manifest to send to the second update
            manifest_in_order = create_in_order_manifest(entity_type, body_file, bpm_after_first_update, manifest_data, session=self.session, base_url=self.config['base_url'], describe_fn=self.describe)

            #create the payload for the second update
            print("PARENT TYPE")
            print(parent_type)
            match parent_type:
                case "bom":
                    payload = {
                        "ds": {
                            "BpMethod": [],
                            "BpDirective": [bpm_after_first_update, manifest_in_order],
                        }
                    }
                case "table":
                    print("should be here")
                    print(json.dumps(manifest_in_order, indent=2))
                    manifest_in_order["BpMethodCode"] = y[1]["returnObj"]["BpMethod"][0]["BpMethodCode"]
                    new_bpm["Name"] = manifest_data["bpmConfig"]["Name"]
                    payload = {
                        "ds": {
                                "BpDirective": [new_bpm, manifest_in_order],
                                "BpMethod": [],
                            }
                        
                    }
                case _:
                    raise Exception(f"Invalid parent type: {parent_type}")
            print("SECOND UPDATE PAYLOAD")
            print(json.dumps(payload, indent=2))

            #send the second update 
            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"Second BPM Update Failed: {response.status_code} {response.text}")

            # get the bpm after the second update
            bpm_after_second_update = response.json()["parameters"]["ds"]["BpDirective"][0]

            print("BPM AFTER SECOND UPDATE")
            print(json.dumps(bpm_after_second_update, indent=2))

            # update manifest with fileds set by api call
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_second_update[key]
            
            # save the manifest to the file
            with open(manifest_file_path, "w") as f:
                json.dump(manifest_data, f, indent=2)

            #return the bpm after the second update
            return (bpm_after_second_update, False)
          #--------------------------------------------------------
        #A bpm was alread created, updating the bpm with the manifest data
        manifest_data["bpmConfig"]["RowMod"] = "U"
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

       # print(f"payload: {json.dumps(payload, indent=2)}")
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload)

        if response.status_code != 200:
            raise Exception(f"Failed to update bpm: {response.status_code} {response.text}")

        #return the bpm after the update
        #(bpm_data, updated)
        return (response.json()["parameters"]["ds"]["BpDirective"][0], True)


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


    def _bpm_name_exists(self, directive_name: str, bpm_data: list[dict]) -> tuple[bool, dict | None]:
        """Check if the bpm name exists in the system.

        Args:
            directive_name: The name of the directive to check.
            entity_id: The UUID of the entity to check.
        """
        print(f"bpm_data: {json.dumps(bpm_data, indent=2)}")
        for bpm in bpm_data:
            if bpm["Name"] == directive_name:
                return True, bpm
        return False, None
