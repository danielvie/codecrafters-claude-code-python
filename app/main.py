import argparse
import json
import os
from typing import cast

from openai import OpenAI
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionMessageToolCall,
    ChatCompletionToolMessageParam,
)
from tools import tool_read_spec, tool_write_spec, tool_read, tool_write

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)


    messages: list[ChatCompletionMessageParam] = [{"role": "user", "content": args.p}]

    for _ in range(15):
        response = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages=messages,
            tools=[tool_read_spec, tool_write_spec],
        )
        message = response.choices[0].message

        # append response to messages
        messages.append(cast(ChatCompletionAssistantMessageParam, message))

        # if not response.choices or len(response.choices) == 0:
        #     raise RuntimeError("no choices in response")
    
        # You can use print statements as follows for debugging, they'll be visible when running tests.
        # print("Logs from your program will appear here!", file=sys.stderr)
    
        # print(chat.model_dump_json(indent=2))
        
        tool_calls = message.tool_calls
    
        # check tools
        if tool_calls:
            for tool_call in tool_calls:
                # if tool_call.type != "function":
                #     raise RuntimeError(f"unsipported tool call type: {tool_call.type}")
            
                # read file
                    
                tool_call_function = cast(ChatCompletionMessageToolCall, tool_call)
                tool_function_name = tool_call_function.function.name.lower()
                
                tool_function_args = tool_call_function.function.arguments
                tool_function_filepath = json.loads(tool_function_args)["file_path"]
                
                result = ''
                match(tool_function_name):
                    case "read":
                        result = tool_read(tool_call_function)
                    case "write":
                        result = tool_write(tool_call_function)
                
                messages.append(cast(ChatCompletionToolMessageParam, {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": result,
                            }))
        else:
            print(response.choices[0].message.content)
            break
    
        # TODO: Uncomment the following line to pass the first stage


if __name__ == "__main__":
    main()
