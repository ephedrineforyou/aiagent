import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from call_function import available_functions, call_function
from prompts import system_prompt

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
function_call_results = []
prompt_tokens = 0
response_tokens = 0

for _ in range(20):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt, temperature=0, tools=[available_functions]
        ),
    )

    if response.usage_metadata is not None:
        prompt_tokens += response.usage_metadata.prompt_token_count
        response_tokens += response.usage_metadata.candidates_token_count
    else:
        raise RuntimeError("Response metadata is None")

    if len(response.candidates) > 0:
        for candidate in response.candidates:
            messages.append(candidate)

    if response.function_calls:
        if args.verbose:
            print(
                f"User prompt: {args.user_prompt}\nPrompt tokens: {prompt_tokens}\nResponse tokens: {response_tokens}\n"
            )
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, args.verbose)
    else:
        if args.verbose:
            print(
                f"User prompt: {args.user_prompt}\nPrompt tokens: {prompt_tokens}\nResponse tokens: {response_tokens}\nResponse:\n{response.text}"
            )
        else:
            print(f"Response:\n{response.text}")
        break

    if len(function_call_result.parts) == 0:
        raise Exception("0 Function Calls Made")

    if not function_call_result.parts[0].function_response:
        raise Exception("No Function Response Object")

    if not function_call_result.parts[0].function_response.response:
        raise Exception("No .response within the function response object")

    function_call_results.append(function_call_result.parts[0])
    messages.append(types.Content(role="user", parts=function_call_results))

    if args.verbose:
        print(f"-> {function_call_result.parts[0].function_response.response}")

    if _ == 19:
        print("Reached end of allowed iterations without final response, exiting")
        exit(1)
