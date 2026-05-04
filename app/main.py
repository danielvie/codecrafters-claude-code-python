import argparse
import json
import os
from typing import cast

from openai import OpenAI
from openai.types.chat import (
    ChatCompletionFunctionToolParam,
    ChatCompletionMessageToolCall,
    ChatCompletionMessageParam, ChatCompletionAssistantMessageParam, ChatCompletionToolMessageParam,
)

API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


tool_read_spec: ChatCompletionFunctionToolParam = {
  "type": "function",
  "function": {
    "name": "Read",
    "description": "Read and return the contents of a file",
    "parameters": {
      "type": "object",
      "properties": {
        "file_path": {
          "type": "string",
          "description": "The path to the file to read"
        }
      },
      "required": ["file_path"]
    }
  }
}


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
            tools=[tool_read_spec],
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
                
                # tool_function_name = tool_call_function.function.name
                tool_function_args = tool_call_function.function.arguments
                
                tool_function_filepath = json.loads(tool_function_args)["file_path"]
                
                # print('tool_function_name: ', tool_function_name)
                # print('tool_function_args: ', tool_function_args)
                # print('tool_function_filepath: ', tool_function_filepath)
        
                with open(tool_function_filepath, "r", encoding="utf-8") as f:
                    content = f.read()
        
                messages.append(cast(ChatCompletionToolMessageParam, {
                                "role": "tool",
                                "tool_call_id": tool_call.id,
                                "content": content,
                            }))
        
                print(content)
        else:
            print(response.choices[0].message.content)
    
        # TODO: Uncomment the following line to pass the first stage


if __name__ == "__main__":
    main()
