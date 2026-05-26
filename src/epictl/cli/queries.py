from . import app
from ..client import EpiCtlClient

import typer
import json
from tabulate import tabulate
from rich.syntax import Syntax
from rich.console import Console

console = Console()

@app.command()
def get(
    entity_type: str, 
    output: str = typer.Option("table", help="Output the entities in JSON format.")
) -> None:
    """Get all entities of the given type.

    Args:
        entity_type: The type of entity to get.
        output: The output format to use.
    Examples:
        epictl get boms
        epictl get bpms <bpm_id> --bom-id <bom_id> (get bpm data for a specific BOM)
    """
    e = EpiCtlClient()

    #get the entities
    try:
        entities = e.get(entity_type)
    except Exception as e:
        typer.echo(f"Error getting entities: {e}")
        raise typer.Exit(1)

    #output the entities
    if output == "json":
        #try to echo it as json, format using rich.syntax
        try:
            typer.echo(json.dumps(entities, indent=2))
        except Exception as e:
            typer.echo(f"Error outputting entities as JSON: {e}")
            raise typer.Exit(1)
    else:
        # remove the keys from the entities
        entities = remove_BOM_keys_and_move_sysrowid(entities)

        #try to echo it as a table
        try:
            typer.echo(tabulate(entities, tablefmt="fancy_grid", numalign="center",
    stralign="left", maxcolwidths=50))
        except Exception as e:
            typer.echo(f"Error outputting entities as table: {e}")
            raise typer.Exit(1)

@app.command()
def describe(
    entity_type: str , 
    entity_id: str, 
    aux_id: str = typer.Option(None, "--bom-id", help="The ID of the BOM to get. (used for BPMs)"),
    code: int = typer.Option(-1, "--code", help="How much code to display. -1 for all. (used for BPMs)"),
    output: str = typer.Option("table", help="Output the entity in JSON format.")
) -> None:
    """Get a full readout of a single entity of the given type.

    Args:
        entity_type: The type of entity to get.
        entity_id: The ID of the entity to get.
        aux_id: The ID of the BOM to get. (--bom-id <bom_id>)
        code: The number of lines of code to display. (-1 for all)
        output: The output format to use.
    """
    e = EpiCtlClient()

    #get the entity
    try:
        entity = e.describe(entity_type, entity_id, aux_id, code, output)
    except Exception as e:
        typer.echo(f"Error getting entity: {e}")
        raise typer.Exit(1)


    #output the entity
    if output == "json":
        #try to echo it as json
        try:
            if entity_type == "bpms" or entity_type == "bpm":
                syntax = Syntax(json.dumps(entity[1][0], indent=2), "json", theme="github-dark", line_numbers=False)
                console.print(syntax)
            else:
                syntax = Syntax(json.dumps(entity, indent=2), "json", theme="github-dark", line_numbers=False)
                console.print(syntax)
           
            pass
        except Exception as e:
            typer.echo(f"Error outputting entity as JSON: {e}")
            raise typer.Exit(1)
    else:
        if entity_type == "bpms" or entity_type == "bpm":
            try: 
                print_bpm_code_to_terminal(entity[1][0], code)
            except Exception as e:
                typer.echo(f"Error printing BPM code to terminal: {e}")
                raise typer.Exit(1)
            entity[1] = remove_BPM_keys(entity[1])
            entity[1] = convert_table_format(entity[1])
        else:
            del entity[0][0]["RowMod"]
            entity[0] = convert_table_format(entity[0])
            entity[1] = entity[1]["BpDirective"]
            entity[1] = remove_BPM_keys(entity[1])
            entity[1] = sort_bpm_data(entity[1])

        #try to echo it as a table
        try:    
            if entity[0]:
                print("Business Object")
                typer.echo(tabulate(entity[0], tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
                print("\n")
            if entity[1]:
                print("Business Process Management (BPM)")
                typer.echo(tabulate(entity[1], tablefmt="fancy_grid", numalign="center", stralign="left", maxcolwidths=50))
        except Exception as e:
            typer.echo(f"Error outputting entity as table: {e}")
            raise typer.Exit(1)

#--------------------------
#Printing Code to Terminal |
#--------------------------
def print_bpm_code_to_terminal(bpm: dict, code: int) -> None:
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
        if code == -1:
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
    result = body.find("<DirectiveCondition")
    if result != -1:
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
        "&#xA;": "\\n",
        "&quot;": "\"",
        "&lt;": "<",
        "&gt;": ">",
        "&amp;": "&",
        "&apos;": "'",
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
        if line.strip() == "" or line.strip() == " ":
            continue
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

#--------------------------
#Formatting Entity Data      |
#--------------------------
def remove_BOM_keys_and_move_sysrowid(entity: list[dict]) -> list[dict]:
    """Remove the keys from the entity.

    Args:
        entity: The entity to remove the keys from.
    Returns:
        The entity with the keys removed.
    """
    #remove the keys from the entity
    result = []
    count = 0
    for entry in entity:
        new_entry = {}
        #skip the keys that are not needed
        for key in entry:
            if key in ["Source", "Body", "Thumbnail", "SystemCode", "ObjectNS", "Description", "BusinessObject", "HasRootTransaction", "SysRevID", "RowMod"]:
               continue
            if count == 2:
            #try to move the sysrowid
                try:
                    new_entry["SysRowID"] = entry[key]
                except Exception as e:
                   #processing bpm, no sysrowid, skip
                    continue
            else:
                new_entry[key] = entry[key]
            count += 1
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

def remove_BPM_keys(entity: list[dict]) -> list[dict]:
    """Remove the keys from the entity.

    Args:
        entity: The entity to remove the keys from.
    Returns:
        The entity with the keys removed.
    """
    #remove the keys from the entity
    result = []
    for entry in entity:
        new_entry = {}
        for key in entry:
            if key in ["Body", "Thumbnail", "SysRevID","CGCCode", "ReenterMax", "PreventDeadloops", "VisibilityScope", "DisplayOrder", "CompilerDiagnostics", "BitFlag", "RowMod"]:
               continue
            if key == "Description":
                new_entry[key] = format_description_data(entry[key])
                continue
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

def sort_bpm_data(entity: list[dict]) -> list[dict]:
    """Sort the bpm data.

    Args:
        entity: The bpm data to sort.
    Returns:
        The sorted bpm data.
    """
    #sort the bpm data
    sort_by_directive_type = sorted(entity, key=lambda x: (x["DirectiveType"], x["Order"]))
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