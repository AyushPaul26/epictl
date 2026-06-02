import os
import requests
import json
import typer
from typing import Annotated
import xml.etree.ElementTree as ET
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax
from .constants import BOM_CONTEXT_HEADER, TABLE_CONTEXT_HEADER, CODE_VALIDATION_FUNCTION_DEFINITION, CWD, HOME_DIR
from .utils.queries import get_bom_id, get_table_id, find_entity
console = Console()

class EpiCtlQueries:
    def get(self, entity_type: str, aux_id: str | None = None) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.
            aux_id: The ID of the auxiliary entity to get.
        Examples:
            epictl get boms
            epictl get bpms <bpm_id> --bom-id <bom_id>
        """

        # output array of dictionaries
        results: list[dict] = []

        # add the context header to the session, get boms data regardless of the entity type
        match entity_type.lower():
            case "bom" | "bpm":
                self.session.headers["Context"] = json.dumps(BOM_CONTEXT_HEADER)
                payload = {
                    "source": "BO",
                    "group": "",
                    "whereClause": "",
                    "pageSize": 100,
                    "absolutePage": 1
                }
            case "table":
                self.session.headers["Context"] = json.dumps(TABLE_CONTEXT_HEADER)
                payload = {
                    "absolutePage": 1,
                    "group": "",
                    "pageSize": 100,
                    "source": "DB", 
                    "whereClause": "By BusinessObject"
                }
            case _:
                raise Exception(f"Unknown entity type: {entity_type}")
       
        # get the first page of results
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetDirectiveLandingPageList",
            json=payload,
        )

        if response.status_code != 200:
            raise Exception(f"Failed to get entities: {response.status_code} {response.text}")
        
        # return the response json
        return response.json()

    def describe(self, entity_type: str, entity_id: str, code: int = 10, parent_type: str = "bom", parent_id: str | None = None, output: str = "table") -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
            parent_type: The type of the parent entity to get the child entities from.
            parent_id: The ID of the parent entity to get the child entities from.
            output: The output format to use.
            code: The number of lines of code to display.
        Examples:
            epictl describe boms <bom_id>
            epictl describe bpms <bpm_id> --parent-type bom --bom-id <bom_id>
            epictl describe bpms <bpm_id> --aux-id <bom_id> --code <number of lines of code to display>
        """
        #get the entities based on the entity type and parent type
        if parent_type == "table" or entity_type == "table":
            entity_to_get = "table"
        else:
            entity_to_get = parent_type
        
        #getting the parent entity, either BOM or Table
        match entity_to_get:
            case "bom":
                bom_id = get_bom_id(entity_type, entity_id, parent_id)
                entities = self.get("bom", parent_id)["returnObj"]["BpMethodList"]
                entity = find_entity(entities, bom_id)
            case "table":
                table_id = get_table_id(entity_type, entity_id, parent_id)
                entities = self.get("table", parent_id)["returnObj"]["BpMethodList"]
                entity = find_entity(entities, table_id)
            case _:
                raise Exception(f"Invalid parent type: {parent_type}")

        # find the entity in the list of entitie
        if entity is None:
            raise Exception(f"Entity {entity_id} not found")

        # get the list of BPMs for the entity
        response = self.session.get(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={entity['Source']}&bpMethodCode={entity['BpMethodCode']}",
        )
        if response.status_code != 200:
            raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
        entity_data = response.json()

        if entity_type == "bpm":
            bpm_data = entity_data["returnObj"]["BpDirective"]
            bpm = find_entity(bpm_data, entity_id, key="DirectiveID")
            if bpm is None:
                raise Exception(f"BPM {entity_id} not found")
            # return a list of lists for the tabular output
            return [[], [bpm]]
        
        # return a list of lists for the table output, [BO, bpms] or [table, bpm]
        return [[entity], entity_data]


    def validate_code(self, bodyFile: str, bpm_id: str | None = None, output: str = "table") -> dict: 
        """Validate the code.

        Args:
            code: The code to validate.

        Returns:
            A json object containing the validation results.
        """

        with open(bodyFile, "r") as f:
            code = f.read()

        #get bpm id using manifest file if bpm_id is not provided
        if bpm_id is None:
            with open(os.path.join(HOME_DIR, "manifest.json"), "r") as f:
                manifest_data = json.load(f)
            bpm_id = manifest_data["bpmConfig"]["DirectiveID"]

        #get bpm data
        bpm_data = self.describe("bpm", bpm_id)[1][0]
        if bpm_data is None:
            raise Exception(f"BPM {bpm_id} not found")

        #update the code validation function defintion with specific values
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["id"] = bpm_data["BpMethodCode"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["alias"] = bpm_data["BpMethodCode"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] = bpm_data["BpMethodCode"].split(".")[-2]
        CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["method"] = bpm_data["BpMethodCode"].split(".")[-1]
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"] = CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"] + "Tableset"
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["assembly"] = "Erp.Contracts.BO." + CODE_VALIDATION_FUNCTION_DEFINITION["Target"]["name"]
        CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["TypeName"] = "Erp.Tablesets." + CODE_VALIDATION_FUNCTION_DEFINITION["Arguments"][-1]["Type"]["name"]
        CODE_VALIDATION_FUNCTION_DEFINITION["EfxCurrentFunctionId"] = bpm_data["DirectiveID"]

        #write and read the code validation function definition to and from the file. Gets it in the correct format for api call
        with open(os.path.join(CWD, "code_validation.json"), "w") as f:
            json.dump(CODE_VALIDATION_FUNCTION_DEFINITION, f, indent=2)
        
        with open(os.path.join(CWD, "code_validation.json"), "r") as f:
            cv = json.load(f)

        # Find the ds argument and serialize ONLY its Type field
        for arg in cv["Arguments"]:
            if arg.get("Name") == "ds":
                arg["Type"] = json.dumps(
                    arg["Type"]
                )

        # Final serialization of the whole payload
        final_json = json.dumps(cv)

        code = code.replace("\n", "\r\n")
        code = {
            "Code": code,
            "IsCondition": False,
        }

        payload = {
            "codeSnippetWithScope": json.dumps(code),
            "functionDefinition": final_json,
            "isAsync": False,
        }

        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/ValidateCustomCode",
            json=payload
        )
        
        if response.status_code != 200:
            raise Exception(f"Failed to validate code: {response.status_code} {response.text}")

        
        return response.json()