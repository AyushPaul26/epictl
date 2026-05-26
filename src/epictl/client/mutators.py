import json
import os
import copy
from typing import Annotated
import xml.etree.ElementTree as ET
from .constants import HOME_DIR, MANIFEST_FILE, BOM_CONTEXT_HEADER, NOT_IN_MANIFEST, BPM_DIRECTIVE_KEYS, INITIAL_BPM_UPDATE_CONFIG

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
        """
        #TODO: implement this
        #print(f"Updating entity: {entity_id} of type: {entity_type} with data: {entity_data}")

        #print starting data
        # print("starting data:")
        # print(f"entity_type: {entity_type}")
        # print(f"entity_id: {entity_id}")
        # print(f"entity_data: {entity_data}")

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
            print(f"describe('bpms', {manifest_data['bpmConfig']['DirectiveID']}, {entity_id})")
            bpm_data = self.describe("bpms", manifest_data["bpmConfig"]["DirectiveID"], entity_id)[1][0]
        except Exception as e:
            raise Exception(f"Error getting bpm data: {e}")


        #check if we are updating the body, if yes get the body from the xml file or use the manifest body
        if entity_data.get("Body") is not None:

            #check if manifest has a body
            if manifest_data["bpmConfig"].get("Body") is None:
               #if not get the body string from constants
               body_template = BODY_TEMPLATE["Body"]
               #attach body string to the bpm data
               bpm_data["Body"] = body_template
               bpm_data["RowMod"] = ""

               new_bpm = copy.deepcopy(bpm_data)
              #new_bpm["Body"] = 
               new_bpm["RowMod"] = "U"


                #attach a custom code widget to the body
            #     payload = {
            #         "ds": {
            #             "BpDirective":[new_bpm, bpm_data],
            #             "BpMethod": [],
            #         }
            #     }

            # else: 
            #     body_template = manifest_data["bpmConfig"]["Body"]
        


        #update the bpm data with the entity data
        new_bpm_data = copy.deepcopy(bpm_data)
        for key in entity_data:
            if entity_data[key] is not None:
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
        entity_id: str,
        #todo: add other options here, such as --name, --group, etc.
    ) -> None:
        """Apply an entity to the Epicor system.

        Args:
            entity_type: The type of entity to apply.
            entity_id: The UUID of the entity to apply.
        Examples:
            epictl apply bpm --file manifest.json --bom-id <bom_id>
        """
        # make or load manifest file
        manifest_file_path = os.path.join(HOME_DIR, "manifest.json")
        if os.path.exists(manifest_file_path):
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
        else:
            manifest_data = MANIFEST_FILE
            with open(manifest_file_path, "w") as f:
                json.dump(manifest_data, f, indent=2)

       
        bom_data = self.describe("boms", entity_id=entity_id)  # returns a list of lists, [0] is the bom data, [1] is the list of bpm data

        #determine if manifest already has a corresponding bpm in the system
        is_created = False
        directive_name = manifest_data["bpmConfig"].get("Name", "")
        print(f"directive_name: {directive_name}")
        if len(directive_name) > 0: #if the directive name is not empty
            if self._bpm_name_exists(directive_name, entity_id):
                is_created = True
                print("duplicate detected, no changes made")

        if not is_created:
            #send api request to create a new bpm
            payload = {
                "bpMethodCode": bom_data[0][0]["BpMethodCode"],
                "directiveType": 1,
                "ds": bom_data[1],
                "source": bom_data[0][0]["Source"],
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
                raise Exception("Failed to create new bpm")

            new_bpm["RowMod"] = ""

            # print("response:")
            # print(json.dumps(response.json(), indent=2)) #-> got our new fully uninitialized bpm object
        

            # bom_data = self.describe("boms", entity_id)
            # print("bom data:")
            # print(json.dumps(bom_data[1], indent=2))


            #update the initial bpm with the data from the initial bpm update config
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
                raise Exception(f"Failed to update initial bpm: {response.status_code} {response.text}")

            # print("response:")
            # print(json.dumps(response.json(), indent=2))
            
            # get the bpm after the first update
            bpm_after_first_update = response.json()["parameters"]["ds"]["BpDirective"][0]

            #update the new bpm with the data from manifest
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_first_update[key]
            manifest_data["bpmConfig"]["RowMod"] = "U"
            
            #create the manifest in order
            manifest_in_order = {}
            for key in BPM_DIRECTIVE_KEYS:
                manifest_in_order[key] = manifest_data["bpmConfig"][key]

            #create the payload for the second update
            payload = {
                "ds": {
                    "BpMethod": [],
                    "BpDirective": [bpm_after_first_update, manifest_in_order],
                }
            }

            # print("payload:")
            # print(json.dumps(payload, indent=2))

            #send the second update
            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/Update",
                json=payload
            )

            if response.status_code != 200:
                raise Exception(f"Failed to update new bpm: {response.status_code} {response.text}")

            print("response:")
            print(json.dumps(response.json(), indent=2))

            # get the bpm after the second update
            bpm_after_second_update = response.json()["parameters"]["ds"]["BpDirective"][0]

            # update manifest with fileds set by api call
            for key in NOT_IN_MANIFEST:
                manifest_data["bpmConfig"][key] = bpm_after_second_update[key]
                print("manifest:")
                print(json.dumps(manifest_data, indent=2))
            
            # save the manifest to the file
            with open(manifest_file_path, "w") as f:
                json.dump(manifest_data, f, indent=2)



    def _bpm_name_exists(self, directive_name: str, entity_id: str) -> bool:
        """Check if the bpm name exists in the system.

        Args:
            directive_name: The name of the directive to check.
        """
        bpms = self.describe("boms", entity_id)[1]
        for bpm in bpms["BpDirective"]:
            if bpm["Name"] == directive_name:
                return True
        return False
