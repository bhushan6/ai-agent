import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import call_function
from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.write_file import schema_write_file
from functions.edit_file import schema_edit_file
from functions.run_python_file import schema_run_python_file

def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)

    args = sys.argv
    if len(args) < 2:
        print("Please provide prompt")
        sys.exit(1)
    verbose_flag = "--verbose" in args
    if verbose_flag:
        args.remove("--verbose")
    if len(args) > 2:
        WORKING_DIRECTORY = args[2]
    else:
        WORKING_DIRECTORY = "calculator"

    system_prompt = f"""
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files
- edit the file content

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons. And your Current working directory is {WORKING_DIRECTORY}
"""

    prompt = args[1]
    messages = [
        types.Content(role="user", parts=[types.Part(text=prompt)])
    ]
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
            schema_edit_file
        ]
    )
    config=types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )

    MAX_ITERATION = 20

    for i in range(0, MAX_ITERATION):
        response = client.models.generate_content(
            model='gemini-2.0-flash-001', 
            contents=messages,
            config=config
        )

        # print(response.text)
        if response is None or response.usage_metadata is None:
            print("No response or usage data")
            return
        if verbose_flag:
            print(f"User Prompt: {prompt}")
            print(f"Prompt Token: {response.usage_metadata.prompt_token_count}")
            print(f"total token: {response.usage_metadata.candidates_token_count}")
        if response.candidates:
            for candidate in response.candidates:
                if not candidate is None and not candidate.content is None:
                     messages.append(candidate.content)
               
        if response.function_calls:
            for function_call in response.function_calls:
                result = call_function(function_call, WORKING_DIRECTORY)
                # if result.parts[0] is None:
                #     continue
                print(result.parts[0])
                messages.append(result)
        else:
            print(f"text: {response.text}")
            return;

main()
print("DONE")