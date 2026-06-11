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
    get_table_columns,
    bpm_name_exists,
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

    BPM_KEYS_TO_KEEP,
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
            bpm_old_state = manifest_data["bpmConfig"]
            
        else: 
            # the bpm is not in a manifest file, get it from the system
            try: 
                bpm_old_state = self.describe(entity_type, entity_id, parent_type=parent_type, parent_id=parent_id)[1][0]
            except Exception as e:
                raise Exception(f"Could not get bpm to update from system: {e}")
    
        #check if we are updating the body, if yes get the body from the xml file or use the manifest body
        #assuming already have the bpm data we want to update and validate the code
        updated_body = False
        if entity_data.get("Body"):
            print("UPDATING BODY")
            with open(entity_data["Body"], "r") as f:
                code = f.read() 
                validation_results = validate_code(bpm_data=bpm_old_state, session=self.session, base_url=self.config['base_url'], code=code, entity_type=entity_type)
                if validation_results["returnObj"]["diagnostics"]:
                    raise Exception(f"Code validation failed: {validation_results['returnObj']['diagnostics']}")
                updated_body = True

        #update the bpm data with the entity data
        new_bpm_data = copy.deepcopy(bpm_old_state)
        for key in entity_data:
            if entity_data[key] is not None:
                if key == "Body" and updated_body:
                    BODY_PAYLOAD["Nodes"][0]["Action"]["Code"] = code
                    new_bpm_data[key] = json.dumps(BODY_PAYLOAD)  
                else:
                    new_bpm_data[key] = entity_data[key]
        bpm_old_state["RowMod"] = ""
        new_bpm_data["RowMod"] = "U"


        #update the bpm data with the entity data
        payload = {
                "ds": {
                    "BpMethod": [],
                    "BpDirective": [bpm_old_state, new_bpm_data],
                }
            }

        # print("PAYLOAD")
        # print(json.dumps(payload, indent=2))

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
        bodyfile: str | None,
    ) -> tuple[dict | None, bool]:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            filename: The file to apply the entity from.
            bodyfile: The file path to the body code file.
        Examples:
            epictl apply bpm --file manifest.json --bodyfile <body_code_file_path>
        """
        # check if the filename is a json file, if not add .json to the filename
        if filename.split(".")[-1] != "json":
            filename = filename + ".json"
        
        print("FILENAME: ", filename)
        print("HOME_DIR: ", HOME_DIR)
        manifest_file_path = os.path.join(HOME_DIR, filename)

        # load the manifest data and get parent id (id of Method Directive or Data Directive)
        try: 
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
        except Exception as e:
            raise Exception(f"Error loading manifest file for applying {entity_type}: {e}")

        parent_type = manifest_data["epictl"]["parent_type"]
        parent_id = "bomId" if parent_type == "bom" else "tableId"
        if manifest_data.get("epictl", {}).get(parent_id, None) is None:
            raise Exception(f"{parent_id} required in manifest file")

        # print(f"{parent_id}: {manifest_data[parent_id]}")
        #get both the bom and bpm data
        entity_data = self.describe(parent_type, manifest_data["epictl"][parent_id])  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        #determine if manifest already has a corresponding bpm in the system
        is_created = True
        bpm_id = manifest_data["bpmConfig"].get("DirectiveID", "")
        print("bpm_id: ", bpm_id)
        if bpm_id: #if the bpm id is not empty
            try:
                bom_data = self.describe(
                    entity_type=entity_type, 
                    entity_id=bpm_id, 
                    parent_type=parent_type, 
                    parent_id=manifest_data["epictl"][parent_id]
                )[1][0]
                print("BOM DATA")
                print(json.dumps(bom_data, indent=2))
            except Exception as e:
                if "BPM" in str(e) and "not found" in str(e):
                    is_created = False #if error, bpm has not been created yet

        print("is_created: ", is_created)
        if not is_created:
            #send api request to create a new bpm
            payload = create_new_bpm_payload(entity_type, parent_type, entity_data)
            print("PAYLOAD")
            print(json.dumps(payload, indent=2))

            initial_bpm_response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetNewBpDirectiveEx",
                json=payload,
            )
            print("INITIAL BPM RESPONSE")
            print(json.dumps(initial_bpm_response.json(), indent=2))
            if initial_bpm_response.status_code != 200:
                raise Exception(f"Failed to create new bpm: {response.status_code} {response.text}")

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

                #update the manifest with the data from the bpm after the first update
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
                manifest_data["bpmConfig"]["RowMod"] = "U"

                #create in order manifest to send to the second update
                manifest_in_order = create_in_order_manifest(
                    bodyfile=bodyfile, 
                    bpm_after_first_update=bpm_after_first_update, 
                    manifest_data=manifest_data, 
                    session=self.session, 
                    base_url=self.config['base_url'], 
                    parent_type=parent_type,
                )
                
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
                manifest_data["epictl"]["parent_type"] = parent_type
                #save the manifest to the file
                with open(manifest_file_path, "w") as f:
                    json.dump(manifest_data, f, indent=2)

                return (bpm_after_second_update, False)

            #if the entity is a table, handle separate from the bom 
            else:
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = new_bpm[key]

                #update the manifest with the data from the bpm
                manifest_in_order = create_in_order_manifest(
                    bodyfile=bodyfile, 
                    bpm_after_first_update=new_bpm, 
                    manifest_data=manifest_data, 
                    session=self.session, 
                    base_url=self.config['base_url'], 
                    parent_type=parent_type,
                )
                
                payload = {
                    "ds": {
                        "BpDirective": [manifest_in_order],
                        "BpMethod": [],
                    } 
                }

                table_after_update_response = self.session.post(
                    f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                    json=payload
                )

                if table_after_update_response.status_code != 200:
                    raise Exception(f"Table After Update Failed: {table_after_update_response.status_code} {table_after_update_response.text}")

                # get the bpm after the second update
                bpm_after_second_update = table_after_update_response.json()["parameters"]["ds"]["BpDirective"][0]

                # update manifest with fileds set by api call and the columns of the table
                for key in NOT_IN_MANIFEST:
                    manifest_data["bpmConfig"][key] = bpm_after_second_update[key]

                columns, key_columns= get_table_columns(manifest_data["epictl"][parent_id], self.describe)
                manifest_data["epictl"]["columns"] = columns
                manifest_data["epictl"]["keyColumns"] = key_columns
                manifest_data["epictl"]["parent_type"] = parent_type                
                # save the manifest to the file
                with open(manifest_file_path, "w") as f:
                    json.dump(manifest_data, f, indent=2)


                return (bpm_after_second_update, False)

        #-----------------------------
        #Updating an existing bpm    |
        #----------------------------
        # print("UPDATING EXISTING BPM")
        # print("MANIFEST DATA")
        # print(json.dumps(manifest_data["bpmConfig"], indent=2))

        bpm_to_update = self.describe(
            entity_type, 
            manifest_data["bpmConfig"]["DirectiveID"], 
            parent_type=manifest_data["epictl"]["parent_type"],
            parent_id=manifest_data["epictl"][parent_id],
        )[1][0]
        print("BPM TO UPDATE")
        print(json.dumps(bpm_to_update, indent=2))

        new_bpm = copy.deepcopy(bpm_to_update)
        for key in manifest_data["bpmConfig"]:
            if key in BPM_KEYS_TO_KEEP:
                continue
            if key == "Body":
                body_payload = copy.deepcopy(BODY_PAYLOAD)
                with open(bodyfile, "r") as f:
                    code = f.read()
                validation_results = validate_code(
                    bpm_data=bpm_to_update, 
                    session=self.session, 
                    base_url=self.config['base_url'], 
                    code=code, 
                    parent_type=parent_type,
                    manifest_data=manifest_data,
                )
                if validation_results["returnObj"]["diagnostics"]:
                    typer.echo(tabulate(validation_results["returnObj"]["diagnostics"], headers='keys', tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
                    raise Exception("Code validation failed")
                body_payload["Nodes"][0]["Action"]["Code"] = code
                new_bpm[key] = json.dumps(body_payload)
            else:
                new_bpm[key] = manifest_data["bpmConfig"][key]

        new_bpm["RowMod"] = "U"

        print("NEW BPM")
        print(json.dumps(new_bpm, indent=2))

        payload = {
            "ds": {
                "BpDirective": [bpm_to_update, new_bpm],
                "BpMethod": [],
            }
        }

        print("PAYLOAD")
        print(json.dumps(payload, indent=2))

       # print(f"payload: {json.dumps(payload, indent=2)}")
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
            json=payload)

        if response.status_code != 200:
            raise Exception(f"Failed to update bpm: {response.status_code} {response.text}")


        #update the manifest file with the new bpm
          #update the manifest file with the new bpm data
        for key in new_bpm:
            manifest_data["bpmConfig"][key] = new_bpm[key]
        manifest_data["bpmConfig"]["RowMod"] = ""
        with open(manifest_file_path, "w") as f:
            json.dump(manifest_data, f, indent=2)

        print("RESPONSE")
        print(json.dumps(response.json(), indent=2))

        #return the bpm after the update
        return (response.json()["parameters"]["ds"]["BpDirective"][0], True)


    def delete(self, entity_type: str, manifest_file: str) -> None: 
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            manifest_file: The file path to the manifest file.
        
        Examples:
            epictl delete bpm --file manifest.json
        """
        #configure the manifest filename
        if manifest_file.split(".")[-1] != "json":
            manifest_file = manifest_file + ".json"
        #get the manifest file data
        manifest_file_path = os.path.join(HOME_DIR, manifest_file)
        with open(manifest_file_path, "r") as f:
            manifest_data = json.load(f)

        #check if the entity exists in the system
        parent_type = manifest_data["epictl"]["parent_type"]   
        id = "bomId" if parent_type == "bom" else "tableId"

     
        # print("parent_type: ", parent_type)
        # print("entity_type: ", entity_type)
        # print("manifest_data['epictl'][id]: ", manifest_data["epictl"][id])
        try: 
            #print(f"describe call: {entity_type} {manifest_data['bpmConfig']['DirectiveID']} {parent_type} {manifest_data['epictl'][id]}")   
            bpm_data = self.describe(
                entity_type=entity_type, 
                entity_id=manifest_data["bpmConfig"]["DirectiveID"], 
                parent_type=parent_type,
                parent_id=manifest_data["epictl"][id]
            )[1][0]
        except Exception as e:
            raise Exception(f"BPM {manifest_data['bpmConfig']['DirectiveID']} not found in {parent_type} {manifest_data['epictl'][id]}: {e}")
        
        # print("bpm_data")
        # print(json.dumps(bpm_data, indent=2))

        #delete the bpm from the system
        bpm_to_delete = copy.deepcopy(bpm_data)
        bpm_to_delete["RowMod"] = "D"
        payload = {
            "ds": {
                "BpDirective": [bpm_to_delete, bpm_data], 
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
