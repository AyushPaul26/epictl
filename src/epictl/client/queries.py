import requests
import json
import typer
from typing import Annotated
import xml.etree.ElementTree as ET
from rich.console import Console
from rich.table import Table
from rich.syntax import Syntax
from .constants import BOM_CONTEXT_HEADER, BOM_PAYLOAD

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
            case "boms" | "bpms" | "bom" | "bpm":
                self.session.headers["Context"] = json.dumps(BOM_CONTEXT_HEADER)
                payload = BOM_PAYLOAD
            case _:
                raise Exception(f"Unknown entity type: {entity_type}")
       
        # get the first page of results
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetDirectiveLandingPageList",
            json=payload,
        )

        # add the results to the output array
        results.extend(response.json()["returnObj"]["BpMethodList"])
        more_pages = response.json()["parameters"]["morePages"]

        # get the next page of results if there are more pages
        while more_pages:
            response = self.session.post(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetDirectiveLandingPageList",
                json=BOM_PAYLOAD,
            )
            # add the results to the output array
            more_pages = response.json()["parameters"]["morePages"]
            results.extend(response.json()["returnObj"]["BpMethodList"])

        if response.status_code != 200:
            raise Exception(f"Failed to get entities: {response.status_code} {response.text}")
    
        return results

    def describe(self, entity_type: str, entity_id: str, aux_id: str | None = None, code: int = 10, output: str = "table") -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
            output: The output format to use.
            aux_id: The ID of the auxiliary entity to get.
            code: The number of lines of code to display.
        Examples:
            epictl describe boms <bom_id>
            epictl describe bpms <bpm_id> --aux-id <bom_id>
            epictl describe bpms <bpm_id> --aux-id <bom_id> --code <number of lines of code to display>
        """
        # get the list of business objects
        entities = self.get(entity_type)

        # find the business object in the list of business objects
        bom_id = entity_id if entity_type == "boms" or entity_type == "bom" else aux_id
        entity = next((e for e in entities if e["SysRowID"] == bom_id), None)
        if entity is None:
            raise Exception(f"Entity {bom_id} not found")

        # get the list of BPMs for the business object
        response = self.session.get(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={entity['Source']}&bpMethodCode={entity['BpMethodCode']}",
        )
        if response.status_code != 200:
                raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
        
        entity_data = response.json()['returnObj']

        if entity_type == "bpms" or entity_type == "bpm":
            bpm_data = entity_data["BpDirective"]
            # find the BPM in the list of BPMs
            bpm = next((b for b in bpm_data if b["DirectiveID"] == entity_id), None)
            if bpm is None:
                raise Exception(f"BPM {entity_id} not found")

            # return a list of lists for the table output
            return [[], [bpm]]
        
        # return a list of lists for the table output, [BO, bpms]
        return [[entity], entity_data]