from ...client import EpiCtlClientQueriesInterface
import pathlib
from pathlib import Path
import json
from .constants import TABLE_CONTEXT_HEADER
from .utils.queries import validate_code as validate_data_code

class EpiCtlClientDataDirectivesQueries(EpiCtlClientQueriesInterface):
    def __init__(self) -> None:
        super().__init__()
    
    def get(self, entity_type: str,) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.
        Examples:
            epictl get tables
        """
        # add the context header to the session
        self.session.headers["Context"] = json.dumps(TABLE_CONTEXT_HEADER)
        payload = {
            "absolutePage": 1,
            "group": "",
            "pageSize": 100,
            "source": "DB", 
            "whereClause": "By BusinessObject"
        }
       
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
            epictl describe tables <table_id>
            epictl describe bpm <bpm_id> --parent-type <parent_type> --parent-id <parent_id> --code <code:int>
        """

        #check if file is provided, if so load the manifest data (manifest file only for bpms)
        if file:
            if file.split(".")[-1] != "json":
                file = file + ".json"  #add .json to the filename if it's not there
            manifest_file_path = pathlib.Path.home() / file
            with open(manifest_file_path, "r") as f:
                manifest_data = json.load(f)
            return [[], [manifest_data["bpmConfig"]]]

        #entity to get is a table, not a bpm
        if entity_type != "bpm":
            tables = self.get("table")["returnObj"]["BpMethodList"]
            parent_entity = find_entity(tables, entity_id)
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
        tables = self.get("table")["returnObj"]["BpMethodList"]
        parent_entity = find_entity(tables, parent_id)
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


    def validate_code(
        self, 
        manifest_file: str,
        body_file: str,
        code: str | None = None,
    ) -> dict:
        """Validate the code.

        Args:
            manifest_file: The manifest file to use.
            body_file: The body file to use.
            code: The code to validate.
        Returns:
            The validation results.
        """
        bpm_data = json.loads((Path.home() / manifest_file).read_text())
        validation_results = validate_data_code(
            bpm_data=bpm_data["bpmConfig"], 
            session=self.session, 
            base_url=self.config['base_url'], 
            body_file=body_file, 
            code=code,
            manifest_data=bpm_data,
        )

        return validation_results

def find_entity(entities: list[dict], entity_id: str, key: str = "SysRowID") -> dict | None:
    """Find the entity in the list of entities.

    Args:
        entities: The list of entities to search through.
        entity_id: The ID of the entity to find.
        key: The key to use to find the entity.
    Returns:
        The entity if found, None otherwise.
    """
    for entity in entities:
        if entity[key] == entity_id:
            return entity
    return None