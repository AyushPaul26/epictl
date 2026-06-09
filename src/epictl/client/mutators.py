import json
import os
import xml.etree.ElementTree as ET
import copy
import typer
from tabulate import tabulate
from typing import Annotated
import xml.etree.ElementTree as ET
from .utils.mutators import (
    create_in_order_manifest, 
    get_initial_bom_bpm, 
    create_new_bpm_payload, 
    get_parent_data, 
    get_table_columns
)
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
        parent_type: str | None,
        parent_id: str | None,
        #todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Update an existing entity of the given type.

        Args:
            entity_type: The type of entity to update.
            entity_id: The UUID of the entity to update.
            entity_data: The data for the updated entity.
            parent_type: The type of the parent entity.
            parent_id: The ID of the parent entity.
        Examples:
            epictl update bpm <bpm_id> --name "New BPM" --description "New BPM description" --is-enabled F --order 30
        """
        print("UPDATE METHOD CALLED")
        print(f"entity_type: {entity_type}")
        print(f"entity_id: {entity_id}")
        print(f"parent_type: {parent_type}")
        print(f"parent_id: {parent_id}")
        #print(f"entity_data: {json.dumps(entity_data, indent=2)}")

        #if parent type is not provided, check the manifest file for the data
        if parent_id is None:
            match parent_type:
                case "bom": 
                    file_name = "manifest.json"
                case "table":
                    file_name = "manifest2.json"
                case None:
                    raise Exception("Parent type is required")
                case _:
                    raise Exception(f"Invalid parent type: {parent_type}")

            print("FILE NAME")
            print(file_name)
            #get the manifest data to check if bpm exists in the system
            manifest_file_path = os.path.join(HOME_DIR, file_name)
            if os.path.exists(manifest_file_path):
                with open(manifest_file_path, "r") as f:
                    manifest_data = json.load(f)
            else:
                raise Exception("No manifest file found, run 'epictl apply' to create one")

            #ensure bpm exists in the system and get parent id
            if manifest_data["bpmConfig"]["DirectiveID"] is None:
                raise Exception("No directive ID found in the manifest file, run 'epictl apply' to create one")
            
            #get the bpm to update from the system
            print("MANIFEST DATA")
            print(json.dumps(manifest_data, indent=2))
            bpm_old_state = manifest_data["bpmConfig"]
            
        else: 
            # the bpm is not in a manifest file, get it from the system
            try: 
                bpm_old_state = self.describe(entity_type, entity_id, parent_type=parent_type, parent_id=parent_id)[1][0]
            except Exception as e:
                raise Exception(f"Could not get bpm to update from system: {e}")

        # print("PARENT DATA")
        # print(json.dumps(parent_data, indent=2))
        print("BPM TO UPDATE")
        print(json.dumps(bpm_old_state, indent=2))
        #return
    
        #check if we are updating the body, if yes get the body from the xml file or use the manifest body
        #assuming already have the bpm data we want to update and validate the code
        updated_body = False
        if entity_data.get("Body"):
            print("UPDATING BODY")
            with open(entity_data["Body"], "r") as f:
                code = f.read() 
                validation_results = validate_code(entity_type, bpm_data=bpm_old_state, session=self.session, base_url=self.config['base_url'], code=code, entity_data=entity_data)
                if validation_results["returnObj"]["diagnostics"]:
                    raise Exception(f"Code validation failed: {validation_results['returnObj']['diagnostics']}")
                updated_body = True

        print("AFTER BODY UPDATE and CODE VALIDATION")

        #update the bpm data with the entity data
        new_bpm_data = copy.deepcopy(bpm_old_state)
        print("NEW BPM DATA")
        print(json.dumps(new_bpm_data, indent=2))
        for key in entity_data:
            if entity_data[key] is not None:
                if key == "Body" and updated_body:
                    BODY_PAYLOAD["Nodes"][0]["Action"]["Code"] = code
                    new_bpm_data[key] = json.dumps(BODY_PAYLOAD)  
                else:
                    new_bpm_data[key] = entity_data[key]
        bpm_old_state["RowMod"] = ""
        new_bpm_data["RowMod"] = "U"

        print("NEW BPM ")
        print(json.dumps(new_bpm_data, indent=2))

        #update the bpm data with the entity data
        payload = {
                "ds": {
                    "BpMethod": [],
                    "BpDirective": [bpm_old_state, new_bpm_data],
                }
            }

        print("PAYLOAD")
        print(json.dumps(payload, indent=2))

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
        print("PARAMETER INFO")
        print(f"entity_type: {entity_type}")
        print(f"parent_type: {parent_type}")
        print(f"filename: {filename}")
        print(f"body_file: {body_file}")
        # check if the filename is a json file, if not add .json to the filename
        if filename.split(".")[-1] != "json":
            filename = filename + ".json"

        # get the manifest file path
        manifest_file_path = os.path.join(HOME_DIR, filename)

        # load the manifest data and get parent id (id of BOM or Data Directive)
        try: 
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
        except Exception as e:
            raise Exception(f"Error loading manifest file: {e}")

        # print(f"manifest file path: {manifest_file_path}")
        # print("MANIFEST DATA")
        # print(json.dumps(manifest_data, indent=2))

        parent_id = "bomId" if parent_type == "bom" else "tableId"
        if manifest_data.get("epictl", {}).get(parent_id, None) is None:
            raise Exception(f"{parent_id} required in manifest file")

        # print(f"{parent_id}: {manifest_data[parent_id]}")
        #get both the bom and bpm data
        entity_data = self.describe(parent_type, manifest_data["epictl"][parent_id])  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        #determine if manifest already has a corresponding bpm in the system
        is_created = False
        directive_name = manifest_data["bpmConfig"].get("Name", "")
        if len(directive_name) > 0: #if the directive name is not empty
            exists, bpm_to_update = self._bpm_name_exists(directive_name, entity_data[1]["returnObj"]["BpDirective"])
            if exists:
                is_created = True

       
        if not is_created:
            #send api request to create a new bpm
            payload = create_new_bpm_payload(entity_type, parent_type, entity_data)

            initial_bpm_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetNewBpDirectiveEx",
                json=payload,
            )

            if initial_bpm_response.status_code != 200:
                raise Exception(f"Failed to create new bpm: {response.status_code} {response.text}")

            print("INITIAL BPM RESPONSE SHOULD BE TABLE")
            print(json.dumps(initial_bpm_response.json(), indent=2))

            #get the new bpm object from the response
            for bpm in initial_bpm_response.json()["parameters"]["ds"]["BpDirective"]:
                if bpm["RowMod"] == "A":
                    new_bpm = bpm
                    break

            if new_bpm is None:
                raise Exception("New BPM is None: Failed to create new BPM")
            # print("NEW BPM")
            # print(json.dumps(new_bpm, indent=2))

            #if the entity is a bom, handle separate from the table
            if entity_type != "table" and parent_type != "table":
                first_update_response = get_initial_bom_bpm(new_bpm, self.session, self.config['base_url'])

                # get the bpm after the first update
                bpm_after_first_update = first_update_response.json()["parameters"]["ds"]["BpDirective"][0]

                #update the manifest with the data from the bpm after the first update
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
                manifest_data["bpmConfig"]["RowMod"] = "U"

                #create in order manifest to send to the second update
                manifest_in_order = create_in_order_manifest(entity_type, body_file, bpm_after_first_update, manifest_data, session=self.session, base_url=self.config['base_url'])
                
                second_update_payload = {
                    "ds": {
                        "BpDirective": [bpm_after_first_update, manifest_in_order],
                        "BpMethod": [],
                    }
                }

                second_update_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=second_update_payload
                )

                if second_update_response.status_code != 200:
                    raise Exception(f"Second BPM Update Failed: {second_update_response.status_code} {second_update_response.text}")

                # get the bpm after the second update
                bpm_after_second_update = second_update_response.json()["parameters"]["ds"]["BpDirective"][0]

                #copy the new bpm data into the manifest
                manifest_data["bpmConfig"] = bpm_after_second_update
                #save the manifest to the file
                with open(manifest_file_path, "w") as f:
                    json.dump(manifest_data, f, indent=2)

                return (bpm_after_second_update, False)

            #if the entity is a table, handle separate from the bom 
            else:
                # print("NEW BPM")
                # print(json.dumps(new_bpm, indent=2))
                print("MAKING NEW TABLE BPM")
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = new_bpm[key]
                manifest_data["bpmConfig"]["RowMod"] = "A"
                #update the manifest with the data from the bpm
                manifest_in_order = create_in_order_manifest(entity_type, body_file, new_bpm, manifest_data, session=self.session, base_url=self.config['base_url'])
                # print("MANIFEST IN ORDER FOR TABLE SECOND UPDATE")
                # print(json.dumps(manifest_in_order, indent=2))

                if body_file:
                    body_test = manifest_in_order["Body"]
                    manifest_in_order["Body"] = ""

                payload = {
                    "ds": {
                        "BpDirective": [manifest_in_order],
                        "BpMethod": [],
                    } 
                }

                print("TABLE SECOND UPDATE PAYLOAD")
                print(json.dumps(payload, indent=2))

                #send the second update 
                table_after_update_response = self.session.post(
                    f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                    json=payload
                )

                if table_after_update_response.status_code != 200:
                    raise Exception(f"Table After Update Failed: {table_after_update_response.status_code} {table_after_update_response.text}")

                # get the bpm after the second update
                bpm_after_second_update = table_after_update_response.json()["parameters"]["ds"]["BpDirective"][0]

                # print("BPM AFTER SECOND UPDATE")
                # print(json.dumps(bpm_after_second_update, indent=2))


                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_second_update[key]

                # print("MANIFEST AFTER SECOND UPDATE")
                # print(json.dumps(manifest_data, indent=2))

                # update manifest with fileds set by api call and the columns of the table
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_second_update[key]

                columns, key_columns= get_table_columns(manifest_data["epictl"][parent_id], self.describe)
                manifest_data["epictl"]["columns"] = columns
                manifest_data["epictl"]["keyColumns"] = key_columns
                
                # save the manifest to the file
                with open(manifest_file_path, "w") as f:
                    json.dump(manifest_data, f, indent=2)


                if body_file:
                    bpm_with_body_update = copy.deepcopy(bpm_after_second_update)
                    bpm_with_body_update["Body"] = body_test

                    payload = {
                        "ds": {
                            "BpDirective": [bpm_after_second_update, bpm_with_body_update],
                        },
                        "BpMethod": []
                    }

                    print("BPM WITH BODY UPDATE PAYLOAD")
                    print(json.dumps(payload, indent=2))

                    response = self.session.post(
                        f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                        json=payload
                    )

                    if response.status_code != 200:
                        raise Exception(f"Failed to update bpm with body: {response.status_code} {response.text}")

                    bpm_after_second_update = response.json()["parameters"]["ds"]["BpDirective"][0]

                #return the bpm after the second update
                return (bpm_after_second_update, False)

        #-----------------------------
        #Updating an existing bpm    |
        #----------------------------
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


    def delete(self, entity_type: str, entity_id: str, parent_id: str) -> None: 
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            entity_id: The UUID of the entity to delete.
        """
        #check if the entity exists in the system
        print(f"parent_id: {parent_id}")        
        try: 
            bpm_data = self.describe(entity_type, parent_id)[1]["BpDirective"]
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
