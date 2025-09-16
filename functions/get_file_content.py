import os
from google.genai import types

MAX_CHARS = 10000

def get_file_content(working_directory: str, file_path: str) -> str:
    """
    Reads the content of a file within a specified directory, with security checks.

    Args:
        working_directory: The directory where the file is expected to be.
        file_path: The relative path to the file.

    Returns:
        The file content as a string, or an error message.
    """
    try:
        # Create absolute paths for security checks
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

        # Security: Prevent directory traversal
        if not abs_file_path.startswith(abs_working_dir):
            return f"Error: '{file_path}' is outside the allowed directory."

        # Validation: Ensure the path is a file
        if not os.path.isfile(abs_file_path):
            return f"Error: '{file_path}' is not a valid file at given location, either it does not exist or its not at the path you provided"

        # Read the file with explicit encoding
        with open(abs_file_path, "r", encoding="utf-8") as f:
            file_content = f.read(MAX_CHARS + 1) # Read one extra character
        
        # Check if the file was truncated
        if len(file_content) > MAX_CHARS:
            return (
                file_content[:MAX_CHARS]
                + f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters...]'
            )
        
        return file_content

    # Be more specific with exceptions
    except (IOError, UnicodeDecodeError) as e:
        return f"Error reading file '{file_path}': {e}"
    except Exception as e:
        return f"An unexpected error occurred: {e}"

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of a specified file from the working directory, limited to the first 10,000 characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to be read.",
            ),
        },
        required=["file_path"],
    ),
)