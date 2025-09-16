import os
import sys
import subprocess
from typing import List, Optional
from google.genai import types

# Default timeout in seconds for the subprocess
DEFAULT_TIMEOUT = 30

def run_python_file(
    working_directory: str,
    file_path: str,
    args: Optional[List[str]] = None,
    timeout: int = DEFAULT_TIMEOUT
) -> str:
    """
    Executes a Python file with arguments in a secure subprocess and captures its output.

    Args:
        working_directory: The base directory to confine the execution.
        file_path: The relative path to the Python script to run.
        args: An optional list of string arguments to pass to the script.
        timeout: The maximum time in seconds the script is allowed to run.

    Returns:
        A string containing the script's STDOUT, STDERR, and exit code,
        or an error message if the execution fails.
    """
    try:
        # Create absolute paths for security validation
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

        # **CRITICAL**: Security checks
        if not abs_file_path.startswith(abs_working_dir):
            return "Error: Cannot run a file outside the allowed directory."
        if not os.path.isfile(abs_file_path):
            return f"Error: File not found at '{file_path}'."

        # Prepare the command list. The first item is the interpreter,
        # the second is the script, and the rest are the arguments.
        command = [sys.executable, abs_file_path]
        if args:
            command.extend(args)
        print(command)

        # Execute the script
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=abs_working_dir
        )
        
        # --- Format the output for clarity ---
        output = []
        if result.stdout:
            output.append(f"--- STDOUT ---\n{result.stdout}")
        if result.stderr:
            output.append(f"--- STDERR ---\n{result.stderr}")
        if not result.stdout and not result.stderr:
            output.append("--- No output produced ---")
        output.append(f"\n--- Script finished with exit code: {result.returncode} ---")

        return "\n\n".join(output)

    except subprocess.TimeoutExpired as e:
        stderr = e.stderr.strip() if e.stderr else "No error output before timeout."
        return f"Error: Execution timed out after {timeout} seconds.\n--- STDERR ---\n{stderr}"
    except Exception as e:
        return f"An unexpected error occurred while trying to run the file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python script within the working directory, captures its STDOUT and STDERR, and returns the output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the Python script to be executed.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="An optional list of string arguments to pass to the script during execution.",
                nullable=True,
            ),
        },
        required=["file_path"],
    ),
)