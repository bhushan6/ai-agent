import os
from google.genai import types

def edit_file(
    working_directory: str,
    file_path: str,
    content_to_replace: str,
    new_content: str
) -> str:
    """
    Finds and replaces all occurrences of a string within a file.

    Args:
        working_directory: The base directory where the file is located.
        file_path: The relative path to the file.
        content_to_replace: The exact string to search for in the file.
        new_content: The string that will replace 'content_to_replace'.

    Returns:
        A string indicating the result of the operation (success, no-op, or error).
    """
    try:
        # Create absolute paths for security validation
        abs_working_dir = os.path.abspath(working_directory)
        abs_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

        # **CRITICAL**: Security check to prevent accessing files outside the directory
        if not abs_file_path.startswith(abs_working_dir):
            return f"Error: Cannot edit file '{file_path}' outside the allowed directory."

        # Ensure the target is an existing file
        if not os.path.isfile(abs_file_path):
            return f"Error: File not found at '{file_path}'."

        # 1. Read the existing content of the file
        with open(abs_file_path, "r", encoding="utf-8") as f:
            original_content = f.read()

        # 2. Check if the content to replace exists to avoid needless writes
        if content_to_replace not in original_content:
            return f"Info: Text to replace was not found in '{file_path}'. No changes made."
        
        # 3. Perform the replacement in memory
        occurrences = original_content.count(content_to_replace)
        modified_content = original_content.replace(content_to_replace, new_content)

        # 4. Write the modified content back to the file, overwriting it
        with open(abs_file_path, "w", encoding="utf-8") as f:
            f.write(modified_content)

        return f"Successfully replaced {occurrences} occurrence(s) in '{file_path}'."

    # Handle potential file system or permission errors
    except IOError as e:
        return f"Error accessing file '{file_path}': {e}"
    # Catch any other unexpected errors
    except Exception as e:
        return f"An unexpected error occurred: {e}"

schema_edit_file = types.FunctionDeclaration(
    name="edit_file",
    description="Performs a find-and-replace operation on all occurrences of a specific string within a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to be edited.",
            ),
            "content_to_replace": types.Schema(
                type=types.Type.STRING,
                description="The exact string to find in the file.",
            ),
            "new_content": types.Schema(
                type=types.Type.STRING,
                description="The string that will replace all occurrences of 'content_to_replace'.",
            ),
        },
        required=["file_path", "content_to_replace", "new_content"],
    ),
)