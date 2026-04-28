import os

from google.genai import types


def get_files_info(working_directory, directory="."):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )

        if directory == ".":
            formatted_info = "Results for current directory:\n"
        else:
            formatted_info = f"Results for '{directory}' directory:\n"

        if not valid_target_dir:
            formatted_info += f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
            return formatted_info

        if not os.path.isdir(target_dir):
            formatted_info += f'Error: "{directory}" is not a directory'
            return formatted_info

        directory_info = []

        for item in os.listdir(target_dir):
            full_path = os.path.join(target_dir, item)
            item_info = str(
                item
                + ": file_size= "
                + str(os.path.getsize(full_path))
                + " bytes, is_dir="
                + str(os.path.isdir(full_path))
            )
            directory_info.append(item_info)

        formatted_info += ("\n").join(directory_info)
        return formatted_info

    except Exception as e:
        return f"Error: {e}"


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory",
            ),
        },
        required=["directory"],
    ),
)
