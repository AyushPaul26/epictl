from ...client import EpiCtlClientMutatorsInterface
import pathlib
from pathlib import Path
import json
import copy
import typer
from tabulate import tabulate
from .constants import HOME_DIR, BPM_KEYS_TO_KEEP, BODY_PAYLOAD, NOT_IN_MANIFEST
from .utils.mutators import get_initial_bom_bpm, create_in_order_manifest
#TODO: move validate code to method utils
from .utils.queries import validate_code

class EpiCtlClientMethodDirectivesMutators(EpiCtlClientMutatorsInterface):
    #TODO: Make the manifest file the single source of truth
    # have the update go through the manifest file and use apply to send changes to epicor


    #TODO: update does not work yet, need total rework
    def update(self, 
        entity_type: str, 
        manifest_file_path: pathlib.Path,
        manifest_data: dict,
        entity_data: list[dict],
        #todo: add other options here, such as --name, --group, etc.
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

        #ensure bpm exists in the system and get parent id
        if manifest_data["bpmConfig"]["DirectiveID"] is None:
            raise Exception("No directive ID found in the manifest file, run 'epictl apply' to create one")
        
        
        # the bpm is not in a manifest file, get it from the system
        try: 
            old_bpm = self.describe(entity_type, manifest_data["bpmConfig"]["DirectiveID"], parent_type=manifest_data["epictl"]["parent_type"], parent_id=manifest_data["epictl"]["bomId"])[1][0]
        except Exception as e:
            raise Exception(f"Could not find bpm: {manifest_data['bpmConfig']['DirectiveID']} for bom {manifest_data['epictl']['parent_type']} {manifest_data['epictl']['bomId']} in epicor. Error: {e}")

        #check if we are updating the body, if yes get the body from the xml file or use the manifest body
        #assuming already have the bpm data we want to update and validate the code
        updated_body = False
        if entity_data.get("Body"):
            try:
                code = (Path.home() / entity_data["Body"]).read_text()
            except Exception as e:
                raise Exception(f"Could not read body file: {entity_data['Body']}. Error: {e}")
            validation_results = validate_code(
                bpm_data=old_bpm, 
                session=self.session, 
                base_url=self.config['base_url'], 
                code=code, 
                parent_type=manifest_data["epictl"]["parent_type"]
            )
            if validation_results["returnObj"]["diagnostics"]:
                raise Exception(f"Code validation failed: {validation_results['returnObj']['diagnostics']}")
            updated_body = True

        #update the bpm data with the entity data
        new_bpm_data = copy.deepcopy(old_bpm)
        for key in entity_data:
            if entity_data[key] is not None:
                if key == "Body" and updated_body:
                    BODY_PAYLOAD["Nodes"][0]["Action"]["Code"] = code
                    new_bpm_data[key] = json.dumps(BODY_PAYLOAD)  
                else:
                    new_bpm_data[key] = entity_data[key]

        #copy new data into manifest file and write to file
        for key in new_bpm_data:
            manifest_data["bpmConfig"][key] = new_bpm_data[key]
        manifest_data["bpmConfig"]["RowMod"] = ""
        try:
            manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
        except Exception as e:
            raise Exception(f"Error writing manifest file for updating {entity_type}: {e}")

        return (manifest_data["bpmConfig"], True)

    def apply(
        self, 
        entity_type: str, 
        manifest_data: dict,
        manifest_file_path: pathlib.Path,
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
        parent_type = manifest_data["epictl"]["parent_type"]
        if manifest_data.get("epictl", {}).get("bomId", None) is None:
            raise Exception("bomId required in manifest file")

        # print(f"{parent_id}: {manifest_data[parent_id]}")
        #get both the bom and bpm data
        bom_data = self.describe("bom", manifest_data["epictl"]["bomId"])  # returns a list of lists, [0] is the bom data, [1] is the list of bpm dataS

        #determine if manifest already has a corresponding bpm in the system
        is_created = True
        bpm_id = manifest_data["bpmConfig"].get("DirectiveID", "")
        print("bpm_id: ", bpm_id)
        if bpm_id: #if the bpm id is not empty
            try:
                bpm_data = self.describe(
                    entity_type=entity_type, 
                    entity_id=bpm_id, 
                    parent_type=parent_type, 
                    parent_id=manifest_data["epictl"]["bomId"]
                )[1][0]
                print("BPM DATA")
                print(json.dumps(bpm_data, indent=2))
            except Exception as e:
                print("ERROR: ", e)
                if "not found" in str(e):
                    is_created = False #if error, bpm has not been created yet
                else:
                    raise Exception(f"Error getting bpm to update: {e}")

        print("BOM DATA")
        print(json.dumps(bom_data, indent=2))
        print("is_created: ", is_created)
        if not is_created:
            #send api request to create a new bpm
            payload = {
                "bpMethodCode": bom_data[0][0]["BpMethodCode"],
                "directiveType": 1,
                "ds": bom_data[1],
                "source": bom_data[0][0]["Source"],
            }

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
            try: 
                manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
            except Exception as e:
                raise Exception(f"Error writing manifest file for applying {entity_type}: {e}")
            # with open(manifest_file_path, "w") as f:
            #     json.dump(manifest_data, f, indent=2)

            return (bpm_after_second_update, False)

        #-----------------------------
        #Updating an existing bpm    |
        #----------------------------
        print("UPDATING EXISTING BPM")
        print("MANIFEST DATA")
        print(json.dumps(manifest_data, indent=2))

        bpm_to_update = self.describe(
            entity_type, 
            manifest_data["bpmConfig"]["DirectiveID"], 
            parent_type=manifest_data["epictl"]["parent_type"],
            parent_id=manifest_data["epictl"]["bomId"],
        )[1][0]
        print("BPM TO UPDATE")
        print(json.dumps(bpm_to_update, indent=2))

        new_bpm = copy.deepcopy(bpm_to_update)
        for key in manifest_data["bpmConfig"]:
            if key in BPM_KEYS_TO_KEEP:
                continue
            if key == "Body":
                print("UPDATING BODY")
                body_payload = copy.deepcopy(BODY_PAYLOAD)
                try:
                    code = Path(bodyfile).read_text()
                except Exception as e:
                    raise Exception(f"Could not read body file: {bodyfile}. Error: {e}")
                print("CODE")
                print(code)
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


        #update the manifest file with the new bpm data
        for key in new_bpm:
            manifest_data["bpmConfig"][key] = response.json()["parameters"]["ds"]["BpDirective"][0][key]
        manifest_data["bpmConfig"]["RowMod"] = ""
        
        try:
            manifest_file_path.write_text(json.dumps(manifest_data, indent=2))
        except Exception as e:
            raise Exception(f"Error writing manifest file for updating {entity_type}: {e}")
        # with open(manifest_file_path, "w") as f:
        #     json.dump(manifest_data, f, indent=2)


        print("RESPONSE")
        print(json.dumps(response.json(), indent=2))

        #return the bpm after the update
        return (response.json()["parameters"]["ds"]["BpDirective"][0], True)

    def delete(self, entity_type: str, manifest_data: dict, manifest_file_path: pathlib.Path) -> None: 
        """Delete an entity from the Epicor system.

        Args:
            entity_type: The type of entity to delete.
            manifest_data: The manifest data.
            manifest_file_path: The file path to the manifest file.
        
        Examples:
            epictl delete bpm --file manifest.json
        """
        #configure the manifest filename
        try: 
            manifest_data = json.loads(manifest_file_path.read_text())
        except Exception as e:
            raise Exception(f"Error loading manifest file for deleting {entity_type}: {e}")

        # with open(manifest_file_path, "r") as f:
        #     manifest_data = json.load(f)

        #check if the entity exists in the system
        parent_type = manifest_data["epictl"]["parent_type"]   

     
        # print("parent_type: ", parent_type)
        # print("entity_type: ", entity_type)
        # print("manifest_data['epictl'][id]: ", manifest_data["epictl"][id])
        try: 
            #print(f"describe call: {entity_type} {manifest_data['bpmConfig']['DirectiveID']} {parent_type} {manifest_data['epictl'][id]}")   
            bpm_data = self.describe(
                entity_type=entity_type, 
                entity_id=manifest_data["bpmConfig"]["DirectiveID"], 
                parent_type=parent_type,
                parent_id=manifest_data["epictl"]["bomId"]
            )[1][0]
        except Exception as e:
            raise Exception(f"BPM {manifest_data['bpmConfig']['DirectiveID']} not found in {parent_type} {manifest_data['epictl']['bomId']}: {e}")
        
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