##import require libraries
from openai import OpenAI
from openai import errors
from dotenv import load_dotenv
from pydantic import BaseModel
import os
import json
import base64

##loads enviroment variables
load_dotenv()

##creating OpenAI client to send requests
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

##defining model usage for learning
models = os.getenv("OPENAI_MODEL")

"""----LLM Request llm Response----"""

# response1 = client.responses.create(
#     model=models,
#     input="what is capital of india"
# )

# print(response1) #gets response data in multiple fields
# print(response1.output_text) #gets exact text response


"""----generating new content----"""

# res2 = client.responses.create(
#     model=models,
#     input="explain python in simple words"
# )

# print(res2.output_text) #gets generated text


"""----Prompts----"""

# response3 = client.responses.create(
#     model=models,

#     #system/developer instructions
#     instructions="You are a professional Python tutor. Explain topics in simple words.",

#     #user prompt
#     input="explain python decorators"
# )

# print(response3.output_text)


"""----Generate parameters----"""

# response4 = client.responses.create(
#     model=models,
#     input="what is AI?",

#     temperature=0.2,
#     top_p=0.8,
#     max_output_tokens=40
# )

# print(response4.output_text)

# Note:
# Some models do not support temperature and top_p.
# Check the selected model's supported parameters.


"""----Chat history----"""

"""1st way"""

## First conversation
# response5 = client.responses.create(
#     model=models,
#     input="My name is Neeraj."
# )

# print(response5.output_text)

## Second conversation
# response6 = client.responses.create(
#     model=models,
#     input="What is my name?",

#     #connects this request to the previous response
#     previous_response_id=response5.id
# )

# print(response6.output_text)


"""2nd way"""

"""Manually maintaining chat history using roles"""

# history = []

# while True:
#     user = input("You: ")

#     if user.lower() == "exit":
#         break

#     history.append({
#         "role": "user",
#         "content": user
#     })

#     res = client.responses.create(
#         model=models,
#         input=history,
#         max_output_tokens=100
#     )

#     print("AI: ", res.output_text)

#     history.append({
#         "role": "assistant",
#         "content": res.output_text
#     })


"""----Structured Json Output----"""

##create class for Structure

# class Resume(BaseModel):
#     name: str
#     skills: list[str]
#     experience: str


# response7 = client.responses.parse(
#     model=models,

#     input=[
#         {
#             "role": "user",
#             "content": """
#             Analyse this resume:
#             Bevara Neeraj Kumar.
#             Skills: Python, Java, SQL.
#             Experience: Fresher.
#             """
#         }
#     ],

#     #Pydantic model defines the required output structure
#     text_format=Resume
# )

# print(response7.output_parsed)

# data = response7.output_parsed

# print(data.name)
# print(data.skills)
# print(data.experience)


"""template for structured output---for production and better use this template----

class MySchema(BaseModel):
    ...

response = client.responses.parse(
    model=models,
    input=prompt,
    text_format=MySchema
)

data = response.output_parsed

"""


"""----Streaming----"""

# response8 = client.responses.create(
#     model=models,
#     input="what is machine learning?",
#     stream=True
# )

# for event in response8:

#     #prints text as it is generated
#     if event.type == "response.output_text.delta":
#         print(event.delta, end="", flush=True)

# print()


"""----Multimodal inputs – Images, PDFs and audio----"""

"""----PDF retrieval----"""

# upload = client.files.create(
#     file=open("BNeeraj_Resume.pdf", "rb"),
#     purpose="user_data"
# )

# response9 = client.responses.create(
#     model=models,
#     input=[
#         {
#             "role": "user",
#             "content": [
#                 {
#                     "type": "input_text",
#                     "text": "Extract the skills from this resume."
#                 },
#                 {
#                     "type": "input_file",
#                     "file_id": upload.id
#                 }
#             ]
#         }
#     ]
# )

# print(response9.output_text)


"""----Image input template----"""

# with open("image.png", "rb") as file:
#     image_bytes = file.read()

# #convert image bytes into base64
# base64_image = base64.b64encode(image_bytes).decode("utf-8")

# response = client.responses.create(
#     model=models,
#     input=[
#         {
#             "role": "user",
#             "content": [
#                 {
#                     "type": "input_text",
#                     "text": "Explain what is present in this image."
#                 },
#                 {
#                     "type": "input_image",
#                     "image_url": f"data:image/png;base64,{base64_image}"
#                 }
#             ]
#         }
#     ]
# )

# print(response.output_text)


"""----Audio input template (speech to text)----"""

# with open("audio.mp3", "rb") as audio_file:

#     transcription = client.audio.transcriptions.create(
#         model="gpt-4o-mini-transcribe",
#         file=audio_file
#     )

# print(transcription.text)


"""----function calling----"""

# # Define the tool
# weather_tool = {
#     "type": "function",
#     "name": "get_weather",
#     "description": "Get the current weather for a given location",
#     "parameters": {
#         "type": "object",
#         "properties": {
#             "location": {
#                 "type": "string",
#                 "description": "The location to get the weather for"
#             }
#         },
#         "required": ["location"],
#         "additionalProperties": False
#     },
#     "strict": True
# }


# # Actual Python function
# def get_weather(location: str):
#     return {
#         "location": location,
#         "temperature": "25°C",
#         "condition": "Sunny"
#     }


# # Step 1: Send the user query
# response = client.responses.create(
#     model=models,
#     input="What is the weather in Delhi?",
#     tools=[weather_tool]
# )


# # Step 2: Collect function results
# function_results = []

# for item in response.output:

#     if item.type == "function_call":

#         print("Function called:", item.name)
#         print("Arguments:", item.arguments)

#         #convert JSON arguments into Python dictionary
#         arguments = json.loads(item.arguments)

#         #Execute the requested Python function
#         if item.name == "get_weather":

#             result = get_weather(**arguments)

#             function_results.append({
#                 "type": "function_call_output",
#                 "call_id": item.call_id,
#                 "output": json.dumps(result)
#             })


# # Step 3: Send results back to OpenAI
# if function_results:

#     follow_up = client.responses.create(
#         model=models,
#         previous_response_id=response.id,
#         input=function_results,
#         tools=[weather_tool]
#     )

#     # Step 4: Print OpenAI's final response
#     print("Final Answer:")
#     print(follow_up.output_text)

# else:
#     print(response.output_text)


"""----error handling----"""

# try:

#     response = client.responses.create(
#         model=models,
#         input="Explain Python"
#     )

#     print(response.output_text)

# except Exception as e:

#     print("Unexpected error:", e)

# #More specific error handling:
#
# from openai import (
#     APIError,
#     RateLimitError,
#     APIConnectionError,
#     APIStatusError
# )
#
# try:
#     response = client.responses.create(
#         model=models,
#         input="Explain Python"
#     )
#
#     print(response.output_text)
#
# except RateLimitError as e:
#     print("Rate limit or quota issue:", e)
#
# except APIConnectionError as e:
#     print("Connection error:", e)
#
# except APIStatusError as e:
#     print("API status error:", e.status_code, e)
#
# except APIError as e:
#     print("OpenAI API error:", e)


"""----Async requests----"""

# from openai import AsyncOpenAI
# import asyncio

# async_client = AsyncOpenAI(
#     api_key=os.getenv("OPENAI_API_KEY")
# )

# async def main():

#     response = await async_client.responses.create(
#         model=models,
#         input="Explain FastAPI"
#     )

#     print(response.output_text)

# asyncio.run(main())


"""----Token usage----"""

# response = client.responses.create(
#     model=models,
#     input="Explain what is RAG in simple words"
# )

# print(response.output_text)

# #Token usage information
# print("Input tokens:", response.usage.input_tokens)
# print("Output tokens:", response.usage.output_tokens)
# print("Total tokens:", response.usage.total_tokens)
