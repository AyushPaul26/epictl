import requests
import json
from typing import Annotated
import xml.etree.ElementTree as ET
from rich.console import Console
from rich.table import Table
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
            epictl get bpms
            epictl get bpms <bpm_id> --bom-id <bom_id>
        """

        # output array of dictionaries
        results: list[dict] = []


        # add the context header to the session
        match entity_type.lower():
            case "boms" | "bpms":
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

    def describe(self, entity_type: str, entity_id: str, bpm_id: str | None = None) -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
            bpm_id: The ID of the BPM to get.
        """
        # get the list of business objects
        entities = self.get(entity_type)

        # find the business object in the list of business objects
        bom_id = entity_id if entity_type == "boms" else bpm_id
        entity = next((e for e in entities if e["SysRowID"] == bom_id), None)
        if entity is None:
            raise Exception(f"Entity {bom_id} not found")

        # get the list of BPMs for the business object
        response = self.session.get(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={entity['Source']}&bpMethodCode={entity['BpMethodCode']}",
        )
        if response.status_code != 200:
                raise Exception(f"Failed to get entity: {response.status_code} {response.text}")
        
        result = response.json()['returnObj']['BpDirective']

        if entity_type == "bpms":
            # find the BPM in the list of BPMs
            bpm = next((b for b in result if b["SysRowID"] == entity_id), None)
            if bpm is None:
                raise Exception(f"BPM {bpm_id} not found")

            # convert the body to a dictionary
            body = bpm["Body"]
            body_code = body_parser(body, "<DirectiveStep.Action>", "</DirectiveStep.Action>")
            body_code_lines = body_code_parser(body_code)
            display_code_line(body_code_lines, isTotal=(True, len(body_code_lines)))
            # return a list of lists for the table output
            return [[], [bpm]]
        
        # return a list of lists for the table output with the entity and the BPMs
        else:
            return [[entity], result]

def body_parser(body: str, start_tag: str, end_tag: str) -> dict:
    """Parse the body of the BPM.

    Args:
        body: The body of the BPM.

    Returns:
        A dictionary representing the body of the BPM.
    """
    # find the start and end tags for the body code
    start_index = body.find(start_tag)
    end_index = body.find(end_tag)

    # return the body between the start and end tags
    return body[start_index:end_index]


def body_code_parser(body_code: str) -> list[str]:
    """Parse the body code of the BPM.

    Args:
        body_code: The body code of the BPM.

    Returns:
        A list of strings representing lines of code of the BPM.
    """
    # start
    start_code_delimiter = body_code.find("ilbma:CustomCodeAction") + len("ilbma:CustomCodeAction") + len("Code=\\\"")
    body_code = clean_code_line(body_code[start_code_delimiter:])
   

    # get lines of code from the body code
    body_code_lines = body_code.split("&#xA;") # first 3 lines of code
    

    # return the body code lines
    return body_code_lines

def clean_code_line(code_line: str) -> str:
    """Clean a line of code.

    Args:
        code_line: The line of code to clean.

    Returns:
        A string representing the cleaned line of code.
    """
    code_line = code_line.replace("&quot;", "")
    return code_line

def display_code_line(code_line: list[str], lines_to_display: int = 3, isTotal: tuple[bool, int] = (False, 0)) -> None:
    """Display a line of code.

    Args:
        code_line: The line of code to display.
        lines_to_display: The number of lines of code to display.
        isTotal: A tuple indicating whether there are more lines of code and the total number of lines of code.
    Returns:
        A string representing the displayed line of code.
    """
    #display the start code
    print("Start Code\n")
    for line in code_line[:lines_to_display]:
        print(line)

    #display the more lines of code if there are more lines of code
    if isTotal[0]:
        for _ in range(3):
            print(" "*10, ".")
        print("\n")
        print(f"More lines of code: {isTotal[1] - lines_to_display}")
    #display the end code

    print("\n")
    print("End Code\n")