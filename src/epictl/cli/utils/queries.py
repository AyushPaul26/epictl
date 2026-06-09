import typer
import json
from rich.syntax import Syntax
from rich.console import Console
from ...client.constants import METHOD_KEYS_TO_KEEP, TABLE_KEYS_TO_KEEP, BPM_KEYS_TO_KEEP

console = Console()

def format_data_for_display(entity_type: str, entity: list[dict], code: int | None = None, parent_type: str | None = None) -> list[dict]:
    """Format the data for display.

    Args:
        entity: The entity to format for display.
    Returns:
        The formatted entity.
    """
    if entity_type == "bpm":
        try: 
            print_bpm_code_to_terminal(entity[1][0], code)
        except Exception as e:
            typer.echo(f"Error printing BPM code to terminal: {e}")
        entity[1] = remove_BPM_keys(entity[1], parent_type)
        entity[1] = convert_table_format(entity[1])
        return entity
    else:
        del entity[0][0]["RowMod"]
        entity[0] = convert_table_format(entity[0])
        entity[1] = entity[1]["returnObj"]["BpDirective"]
        entity[1] = sort_bpm_data(entity[1], entity_type)
        entity[1] = remove_BPM_keys(entity[1], entity_type)
    return [[entity[0]], entity[1]]
   

#--------------------------
#Method Queries Utils     |
#--------------------------
def print_bpm_code_to_terminal(bpm: dict, code: int | None = None) -> None:
    """Print the BPM code to the terminal.

    Args:
        bpm: The BPM entity to print the code to.
        code: The number of lines of code to display.
    """
    body = bpm["Body"]
    if body:
        if has_multiple_custom_code(body):
            raise Exception("Multiple custom code blocks not supported")
        #skip the code display if the body has multiple custom code
        body_code = body_parser(body, "<DirectiveStep.Action>", "</DirectiveStep.Action>")
        body_code_lines = body_code_parser(body_code)
        if code is None or code == -1:
            code = len(body_code_lines)
        display_code(body_code_lines, code, total_lines=len(body_code_lines))

def has_multiple_custom_code(body: str) -> bool:
    """Check if the body has multiple custom code.

    Args:
        body: The body of the BPM.

    Returns:
        A boolean indicating whether the body has multiple custom code.
    """
    #check if the body has multiple custom code
    num_appearances = body.count("ilbma:CustomCodeAction")
    if num_appearances > 1:
        return True
    return False 

def body_parser(body: str, start_tag: str, end_tag: str) -> dict:
    """Parse the body of the BPM.

    Args:
        body: The body of the BPM.
        start_tag: The start tag of the body code.
        end_tag: The end tag of the body code.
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
    # find the start of the code
    start_code_delimiter = body_code.find("ilbma:CustomCodeAction") + len("ilbma:CustomCodeAction") + len("Code=\\\"")
    body_code = clean_code_line(body_code[start_code_delimiter:])

    # get lines of code from the body code
    body_code_lines = body_code.split("\\n")

    # return the body code lines
    return body_code_lines

def clean_code_line(code_line: str) -> str:
    """Clean a line of code.

    Args:
        code_line: The line of code to clean.

    Returns:
        A string representing the cleaned line of code.
    """
    #create a lookup table of keys and values
    lookup_table = {
        "&#xA;": "\n",
        "&quot;": "\"",
        "&lt;": "<",
        "&gt;": ">",
        "&amp;": "&",
        "&apos;": "'",
        "&#xD;": "\r",
    }
    #replace the keys with the values
    for key, value in lookup_table.items():
        code_line = code_line.replace(key, value)
    
    #remove the ExecutionRule from the code line
    if "ExecutionRule" in code_line:
        idx = code_line.find("\" ExecutionRule")
        code_line = code_line[:idx]
    
    #return the cleaned code line
    return code_line

def display_code(code_line: list[str], code_lines: int | None = None, total_lines: int = 0) -> None:
    """Display the code.

    Args:
        code_line: The line of code to display.
        isTotal: A boolean indicating whether there are more lines of code.
        code_lines: The number of lines of code to display.
        total_lines: The total number of lines of code.
    Returns:
        A string representing the displayed line of code.
    """
    count = 0
    typer.echo("\n")
    for line in code_line:
        syntax = Syntax(line, "c#", theme="github-dark", line_numbers=False)
        console.print(syntax)
        count += 1
        #break if the number of lines of code to display is reached
        if count >= code_lines:
            break
    if code_lines != total_lines:
        typer.echo("\n")
        typer.echo(f"More lines of code: {total_lines - count}")
    typer.echo("\n")
    typer.echo("======================================================")


#Formatting Entity Data

def remove_entity_keys_and_move_sysrowid(entity: str, entity_data: list[dict]) -> list[dict]:
    """Remove the keys from the entity.

    Args:
        entity: The entity to remove the keys from.
        entity_data: The data of the entity.
    Returns:
        The entity with the keys removed.
    """
    if entity == "table":
        keys_to_keep = TABLE_KEYS_TO_KEEP
    else:
        keys_to_keep = METHOD_KEYS_TO_KEEP

    #only keep the specified keys
    result = []
    count = 0
    for entry in entity_data:
        new_entry = {}
        #skip the keys that are not needed
        for key in entry:
            if key in keys_to_keep:
                new_entry[key] = entry[key]
        result.append(new_entry)
    return result

def convert_table_format(entity: list[dict]) -> list[list]:
    """Convert the entity to a table format.

    Args:
        entity: The entity to convert to a table format.
    Returns:
        The entity in a table format.
    """
    #convert the entity to a table format
    result = [["Field", "Value"]]
    for entry in entity:
        for key in entry:
            result.append([key, entry[key]])
    return result

def format_describe_BPM_data(entity: list[dict]) -> list[list]:
    """Format the describe BPM data.

    Args:
        entity: The describe BPM data to format.
    Returns:
        The formatted describe BPM data.
    """
    #map DirectiveType to the corresponding name
    map_directive_type = {
        1: "Pre",
        2: "Base",
        3: "Post",
    }
    for entry in entity:
        entry["DirectiveType"] = map_directive_type[entry["DirectiveType"]]
    return entity

def remove_BPM_keys(entity: list[dict], entity_type: str) -> list[dict]:
    """Remove the keys from the entity.

    Args:
        entity: The entity to remove the keys from.
    Returns:
        The entity with the keys removed.
    """
    map_directive_type = {
        "bom": {
            1: "Pre",
            2: "Base",
            3: "Post",
        },
        "table": {
            0: "Standard",
            1: "In-Transaction",
        },
    }
    #remove the keys from the entity
    result = []
    for entry in entity:
        new_entry = {}
        for key in entry:
            if key in BPM_KEYS_TO_KEEP:
                if key == "DirectiveType":
                    new_entry[key] = map_directive_type[entity_type][entry[key]]
                else:
                    new_entry[key] = entry[key]
        result.append(new_entry)
    return result

def format_description_data(description: str) -> str:
    """Format the description data.

    Args:
        description: The description data to format.
    Returns:
        The formatted description data.
    """
    #format the description data
    if description is None:
        return None 
    if len(description) > 25:
        return description[:25] + "..."
    else:
        return description

def sort_bpm_data(entity: list[dict], entity_type: str) -> list[dict]:
    """Sort the bpm data.

    Args:
        entity: The bpm data to sort.
    Returns:
        The sorted bpm data.
    """
    sign = -1 if entity_type == "table" else 1
    #sort the bpm data
    sort_by_directive_type = sorted(entity, key=lambda x: (sign*x["DirectiveType"], x["Order"]))
    return sort_by_directive_type

def format_bpm_data(entity: list[dict]) -> list[dict]:
    """Format the bpm data.

    Args:
        entity: The bpm data to format.
    Returns:
        The formatted bpm data.
    """
    #format the bpm data
    return entity


def update_code_validation_function_definition(entity_type: str, bpm_data: dict) -> None:
    """Update the code validation function definition.

    Args:
        entity_type: The type of entity to update the code validation function definition for.
        bpm_data: The bpm data to update the code validation function definition for.
    """
    if entity_type == "bom":
        with open(os.path.join(CWD, "code_validation.json"), "w") as f:
            json.dump(CODE_VALIDATION_FUNCTION_DEFINITION, f, indent=2)
        with open(os.path.join(CWD, "code_validation.json"), "r") as f:
            return json.load(f)
    else:
        with open(os.path.join(CWD, "table_code_validation.json"), "w") as f:
            json.dump(TABLE_CODE_VALIDATION_FUNCTION_DEFINITION, f, indent=2)
        with open(os.path.join(CWD, "table_code_validation.json"), "r") as f:
            return json.load(f)