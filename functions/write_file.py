import os
from google.genai import types

def write_file(working_directory: str, file_path: str, content: str) -> str:
    """
    Writes content to a file within a specified directory, with security checks.

    This function will create parent directories if they don't exist.
    If the file already exists, its content will be overwritten.

    Args:
        working_directory: The base directory where the file will be written.
        file_path: The relative path to the file (e.g., "output.txt" or "data/log.txt").
        content: The string content to write to the file.

    Returns:
        A string indicating success or detailing an error.
    """
    try:
        # Create absolute paths for security validation
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

        # **CRITICAL**: Security check to prevent writing outside the working directory
        if not abs_file_path.startswith(abs_working_dir):
            return f"Error: Cannot write file '{file_path}' outside the allowed directory."

        # Ensure parent directories exist before trying to write the file
        parent_dir = os.path.dirname(abs_file_path)
        os.makedirs(parent_dir, exist_ok=True)

        # Write the file using 'w' mode to create or overwrite
        with open(abs_file_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        return f"Successfully wrote {len(content)} characters to '{file_path}'."

    # Handle potential file system or permission errors
    except IOError as e:
        return f"Error writing to file '{file_path}': {e}"
    # Catch any other unexpected errors
    except Exception as e:
        return f"An unexpected error occurred: {e}"

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file within the working directory. Creates the file and any necessary parent directories if they do not exist. Overwrites the file if it already exists.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path for the file to be written.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write into the file.",
            ),
        },
        required=["file_path", "content"],
    ),
)