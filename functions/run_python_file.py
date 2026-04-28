import os
import subprocess

from google.genai import types


def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_file_path = (
            os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        )

        if not valid_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if target_file[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]

        if args:
            command.extend(args)

        completed_process = subprocess.run(
            command, capture_output=True, cwd=working_dir_abs, text=True, timeout=30
        )

        completed_process_string = ""
        if completed_process.returncode != 0:
            completed_process_string += (
                f"Process exited with code {completed_process.returncode}\n"
            )
        if not completed_process.stdout and not completed_process.stderr:
            completed_process_string += "No output produced\n"
        if completed_process.stdout:
            completed_process_string += f"STDOUT: {completed_process.stdout}\n"
        if completed_process.stderr:
            completed_process_string += f"STDERR: {completed_process.stderr}\n"

        return completed_process_string

    except Exception as e:
        return f"Error: executing Python File: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file in at a specified file path relative to the working directory, with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of the target file from which to read, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of strings that are optional arguments to append to the execution statement for the python file.",
            ),
        },
        required=["file_path"],
    ),
)
