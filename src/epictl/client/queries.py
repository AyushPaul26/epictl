import requests
import json
from rich.console import Console
from rich.table import Table
from .constants import BOM_CONTEXT_HEADER, BOM_PAYLOAD

console = Console()

class EpiCtlQueries:
    def get(self, entity_type: str) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.

        Examples:
            epictl get boms
            epictl get bpms
        """
        #TODO: implement this

        # output array of dictionaries
        results: list[dict] = []

        # add the context header to the session
        match entity_typ.tolower():
            case "boms":
                self.session.headers["Context"] = json.dumps(BOM_CONTEXT_HEADER)
                payload = BOM_PAYLOAD
            case "bpms":
                self.session.headers["Context"] = json.dumps(BPM_CONTEXT_HEADER) # TODO: implement BPM context header
                payload = BPM_PAYLOAD # TODO: implement BPM payload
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
    

        # print the results as a table, for debugging purposes
        table = Table("BpMethodCode", "Name")
        for bo in results:
            table.add_row(bo["BpMethodCode"], bo["Name"])
        console.print(table)

        return results

    def describe(self, entity_type: str, entity_id: str) -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
        """
        #TODO: implement this
        print(f"TODO: Implement describe for {entity_type} {entity_id}")
        return {
            "entity_type": entity_type,
            "entity_id": entity_id,
            "status": "not implemented",
        }
