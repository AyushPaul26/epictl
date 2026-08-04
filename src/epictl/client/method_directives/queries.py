from ...client import EpiCtlClientQueriesInterface
from pathlib import Path
import json
from .constants import BOM_CONTEXT_HEADER
from .utils.queries import validate_code as validate_method_code, find_entity
from .utils.mutators import get_code_from_body


class EpiCtlClientMethodDirectivesQueries(EpiCtlClientQueriesInterface):
    def __init__(self) -> None:
        super().__init__()

    def get(
        self,
        entity_type: str,
    ) -> list[dict]:
        """Get all entities of the given type.

        Args:
            entity_type: The type of entity to get.
        Examples:
            epictl get boms
        """

        # add the context header to the session, get boms data regardless of the entity type
        if entity_type.lower() == "bom" or entity_type.lower() == "bpm":
            self.session.headers["Context"] = json.dumps(BOM_CONTEXT_HEADER)
            payload = {
                "source": "BO",
                "group": "",
                "whereClause": "",
                "pageSize": 100,
                "absolutePage": 1,
            }

        # get the first page of results
        response = self.session.post(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetDirectiveLandingPageList",
            json=payload,
        )

        if response.status_code != 200:
            raise Exception(
                f"Failed to get entities: {response.status_code} {response.text}"
            )

        # return the response json
        return response.json()

    def describe(
        self,
        entity_type: str,
        entity_id: str,
        file_data: dict | None = None,
        parent_type: str | None = None,
        parent_id: str | None = None,
        with_code: bool = False,
        output: str = "table",
    ) -> dict:
        """Get a full readout of a single entity of the given type.

        Args:
            entity_type: The type of entity to get.
            entity_id: The UUID of the entity to get.
            file: The manifest file to use.
            parent_type: The type of the parent entity to get the child entities from.
            parent_id: The ID of the parent entity to get the child entities from.
            with_code: Whether to include the code in the response.
            output: The output format to use.
            code: The number of lines of code to display.
        Examples:
            epictl describe bom <bom_id>
            epictl describe bpm <bpm_id> --parent-type <parent_type> --parent-id <parent_id> --code <code:int>
        """

        # entity to get is either a bom, not a bpm
        if entity_type != "bpm":
            boms = self.get("bom")["returnObj"]["BpMethodList"]
            parent_entity = find_entity(boms, entity_id)
            if not parent_entity:
                raise Exception(f"Entity '{entity_id}' not found")

            # get the entity's bpms
            response = self.session.get(
                f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={parent_entity['Source']}&bpMethodCode={parent_entity['BpMethodCode']}",
            )
            if response.status_code != 200:
                raise Exception(
                    f"Failed to get entity: {response.status_code} {response.text}"
                )
            bpm_data = response.json()

            if with_code:
                if bpm_data["Body"]:
                    bpm_data["code"] = get_code_from_body(
                        bpm_data["Body"], for_extension=with_code
                    )
                else:
                    bpm_data["code"] = ""

            return [[parent_entity], bpm_data]

        # entity type is a bpm
        # check if file data is provided, if so return the bpm config
        if file_data:
            return [[], [file_data["bpmConfig"]]]

        # get the parent entity
        boms = self.get("bom")["returnObj"]["BpMethodList"]
        parent_entity = find_entity(boms, parent_id)
        if not parent_entity:
            raise Exception(f"Parent Entity '{parent_id}' not found")

        # get the entity's bpms
        response = self.session.get(
            f"{self.config['base_url']}/api/v2/odata/165371/Ice.BO.BpMethodSvc/GetByID?source={parent_entity['Source']}&bpMethodCode={parent_entity['BpMethodCode']}",
        )
        if response.status_code != 200:
            raise Exception(
                f"Failed to get entity: {response.status_code} {response.text}"
            )
        bpm_data = response.json()
        bpm_list = bpm_data["returnObj"]["BpDirective"]
        bpm = find_entity(bpm_list, entity_id, key="DirectiveID")
        if not bpm:
            raise Exception(f"BPM {entity_id} not found")
        if with_code:
            if bpm["Body"]:
                bpm["code"] = get_code_from_body(
                    bpm["Body"], for_extension=with_code
                )
            else:
                bpm["code"] = ""
        return [[], [bpm]]

    def validate_code(
        self,
        manifest_file: Path,
        bodyfile: Path,
        code: str | None = None,
    ) -> dict:
        """Validate the code.

        Args:
            manifest_file: The manifest file to validate the code for.
            bodyfile: The body code file to validate.
            code: The code to validate.
            output: The output format to use.
        Returns:
            The validation results.
        """
        bpm_data = json.load(open(manifest_file))
        validation_results = validate_method_code(
            bpm_data=bpm_data,
            session=self.session,
            base_url=self.config["base_url"],
            bodyfile=bodyfile,
            code=code,
        )

        return validation_results
