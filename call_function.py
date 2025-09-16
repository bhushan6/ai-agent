
from google.genai.types import FunctionCall
from functions.edit_file import edit_file
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.run_python_file import run_python_file
from functions.write_file import write_file
from google.genai import types

def call_function(function_call_part: FunctionCall, WORKING_DIRECTORY: str):
    print(f"Calling function: {function_call_part.name}({function_call_part.args})")

    result = ""

    try:
        if function_call_part.name == "edit_file":
            result = edit_file(WORKING_DIRECTORY, **function_call_part.args)
        elif function_call_part.name == "get_file_content":
            result = get_file_content(WORKING_DIRECTORY, **function_call_part.args)
        elif function_call_part.name == "get_files_info":
            result = get_files_info(WORKING_DIRECTORY, **function_call_part.args)
        elif function_call_part.name == "run_python_file":
            result = run_python_file(WORKING_DIRECTORY, **function_call_part.args)
        elif function_call_part.name == "write_file":
            result = write_file(WORKING_DIRECTORY, **function_call_part.args)
    except Exception as e:
        result = f"Error calling function {function_call_part.name}: {e}"
    
    if result == "":
        return types.Content(
        role="tool",
        parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    # print(result)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    ) 
    

