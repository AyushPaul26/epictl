import os
import requests
import json
import typer
from typing import Annotated
import xml.etree.ElementTree as ET
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax
from .constants import (
    BOM_CONTEXT_HEADER,
    TABLE_CONTEXT_HEADER,
    CODE_VALIDATION_FUNCTION_DEFINITION,
    CWD,
    HOME_DIR,
    MANIFEST_DIRECTORY
)
from .utils.queries import get_directives, get_bom_id, get_table_id, find_entity
console = Console()

class EpiCtlQueries:
    def get(self, entity_type: str,) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.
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

    def describe(
        self, 
        entity_type: str, 
        entity_id: str, 
        file: str | None = None,
        parent_type: str | None = None, 
        parent_id: str | None = None, 
        output: str = "table"
    ) -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
            file: The manifest file to use.
            parent_type: The type of the parent entity to get the child entities from.
            parent_id: The ID of the parent entity to get the child entities from.
            output: The output format to use.
            code: The number of lines of code to display.
        Examples:
            epictl describe boms <bom_id>
            epictl describe tables <table_id>
            epictl describe bpm <bpm_id> --parent-type <parent_type>
            
        """
        #get the entities based on the entity type and parent type
        print("ENTITY TYPE")
        print(entity_type)
        if entity_type != "bpm":
            parent_entity = get_directives(entity_type, entity_id, self.get)
            if not parent_entity:
                raise Exception(f"Parent Entity {entity_id} not found")

            # get the entity's bpms 
            response = self.session.get(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={parent_entity['Source']}&bpMethodCode={parent_entity['BpMethodCode']}",
            )
            if response.status_code != 200:
                raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
            bpm_data = response.json()
            
            return [[parent_entity], bpm_data]
    
        # entity type is a bpm
        parent_entity = get_directives(parent_type, parent_id, self.get)
        if not parent_entity:
            raise Exception(f"Parent Entity {parent_id} not found")
        
        # get the entity's bpms 
        response = self.session.get(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={parent_entity['Source']}&bpMethodCode={parent_entity['BpMethodCode']}",
        )
        if response.status_code != 200:
            raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
        bpm_data = response.json()
        bpm_list = bpm_data["returnObj"]["BpDirective"]
        bpm  = find_entity(bpm_list, entity_id, key="DirectiveID")
        if not bpm:
            raise Exception(f"BPM {entity_id} not found")
        return [[], [bpm]]


        # if not file: 
        #     print("NO FILE PROVIDED")
        # #getting the parent entity, either BOM or Table
        # if file:
        #     manifest_file_path = os.path.join(HOME_DIR, file)
        #     with open(manifest_file_path, "r") as f:
        #         manifest_data = json.load(f)
        #     entities = self.get(manifest_data["epictl"]["parent_type"])["returnObj"]["BpMethodList"]
        #     parent_entity = find_entity(entities, entity_id)
        # else:
        #     match entity_to_get:
        #         case "bom":
        #             bom_id = get_bom_id(entity_to_get, parent_id) # changed from entity_type to entity_to_get
        #             print(f"BOM ID: {bom_id}")
        #             boms = self.get("bom")["returnObj"]["BpMethodList"]
        #             print("BOMS")
        #             print(json.dumps(boms, indent=2))
        #             parent_entity = find_entity(boms, bom_id)
        #             print("PARENT ENTITY")
        #             print(json.dumps(parent_entity, indent=2))
        #         case "table":
        #             print("SHOULD BE HERE")
        #             table_id = get_table_id(entity_to_get, parent_id)
        #             print(f"TABLE ID: {table_id}")
        #             tables = self.get("table")["returnObj"]["BpMethodList"]
        #             print("TABLES")
        #             print(json.dumps(tables, indent=2))
        #             parent_entity = find_entity(tables, table_id)
        #             print("PARENT ENTITY")
        #             print(json.dumps(parent_entity, indent=2))
        #         case _:
        #             raise Exception(f"Invalid parent type: {parent_type}")

        # # find the entity in the list of entitie
        # if parent_entity is None:
        #     raise Exception(f"Parent Entity {entity_id} not found")

        # # get the list of BPMs for the entity
        # response = self.session.get(
        #     f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={parent_entity['Source']}&bpMethodCode={parent_entity['BpMethodCode']}",
        # )
        # if response.status_code != 200:
        #     raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
        # bpm_data = response.json()

        # if entity_type == "bpm":
        #     print("SHOULD BE HERE")
        #     bpm_list = bpm_data["returnObj"]["BpDirective"]
        #     print("BPM LIST")
        #     print(json.dumps(bpm_list, indent=2))
        #     bpm = find_entity(bpm_list, entity_id, key="DirectiveID")
        #     if bpm is None:
        #         raise Exception(f"BPM {entity_id} not found")
        #     # return a list of lists for the tabular output
        #     return [[], [bpm]]
        
        # # return a list of lists for the table output, [BO, bpms] or [table, bpm]
        # return [[parent_entity], bpm_data]

    def set_manifest_directory(self, directory_path: str) -> None:
        """Set the directory to the manifest files.

        Args:
            directory_path: The directory to the manifest files.
        """
        MANIFEST_DIRECTORY = directory_path