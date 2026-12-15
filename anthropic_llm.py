"""IMPORT REQUIRED LIBRARIES"""
import os
import json
import base64
import asyncio

import anthropic
from anthropic import Anthropic, AsyncAnthropic, APIError
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError
""" LOAD ENVIRONMENT VARIABLES AND CREATE ANTHROPIC CLIENT"""
load_dotenv()
# Create Anthropic client to send API requests
client = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

# Model ID is configured through .env
# Use a model available to your Anthropic API account.
model = os.getenv("CLAUDE_MODEL")

if not model:
    raise ValueError("Please configure CLAUDE_MODEL in .env")

""" Helper function to extract text from Claude's response """
# Helper function to extract text from Claude's response
def get_text(response):

    return "\n".join(
        block.text
        for block in response.content
        if block.type == "text"
    )

"""BASIC LLM CALL - REQUEST AND RESPONSE"""
# Claude uses the Messages API.
# messages = input sent to Claude.
# role = user or assistant.
# content = actual message.

# response1 = client.messages.create(
#     model=model,
#     max_tokens=300,
#     messages=[
#         {
#             "role": "user",
#             "content": "What is the capital of India?"
#         }
#     ]
# )

# print(response1)       # Complete response object
# print(get_text(response1))  # Extract generated text

"""PROMPTS - SYSTEM AND USER"""
# System prompt defines how Claude should behave.
# User prompt contains the actual user request.

# response2 = client.messages.create(
#     model=model,
#     max_tokens=500,

#     system="""
#     You are a professional Python tutor.
#     Explain programming concepts in simple words.
#     Always provide small code examples.
#     """,

#     messages=[
#         {
#             "role": "user",
#             "content": "Explain Python decorators"
#         }
#     ]
# )

# print(get_text(response2))

"""GENERATION PARAMETERS"""

# response3 = client.messages.create(
#     model=model,
#     max_tokens=100,

#     stop_sequences=["END"],

#     messages=[
#         {
#             "role": "user",
#             "content": "Explain Artificial Intelligence"
#         }
#     ]
# )

# print(get_text(response3))
## Response metadata:
# print(response3.stop_reason)
# print(response3.usage.input_tokens)
# print(response3.usage.output_tokens)

""" CHAT HISTORY - MULTI-TURN CONVERSATION"""
# history = []

# while True:

#     user_input = input("You: ")

#     if user_input.lower() == "exit":
#         break

#     # Store user message
#     history.append({
#         "role": "user",
#         "content": user_input
#     })

#     response4 = client.messages.create(
#         model=model,
#         max_tokens=300,
#         messages=history
#     )

#     answer = get_text(response4)

#     print("Claude:", answer)
#     history.append({
#         "role": "assistant",
#         "content": response4.content
#     })

"""STRUCTURED JSON OUTPUT WITH PYDANTIC"""
# class Resume(BaseModel):
#     name: str
#     skills: list[str]
#     experience_years: int = Field(
#         ge=0,
#         le=50,
#         description="Total years of experience"
#     )

# Step 2: Send JSON schema to Claude.
# response5 = client.messages.create(
#     model=model,
#     max_tokens=500,

#     messages=[
#         {
#             "role": "user",
#             "content": """
#             Analyse this resume:
#             Name: Bevara Neeraj Kumar.
#             Skills: Python, Java, SQL.
#             Experience: Fresher.
#             """
#         }
#     ],

#     output_config={
#         "format": {
#             "type": "json_schema",
#             "schema": Resume.model_json_schema()
#         }
#     }
# )

# Step 3: Extract JSON response.

# json_response = get_text(response5)

# print(json_response)


# Step 4: Validate JSON using Pydantic.

# try:

#     resume_data = Resume.model_validate_json(
#         json_response
#     )

#     print(resume_data.name)
#     print(resume_data.skills)
#     print(resume_data.experience_years)

# except ValidationError as e:

#     print("Validation failed:", e)


# IMPORTANT:
# output_config.format tells Claude the required JSON schema.
# model_validate_json parses and validates the response.
# Structured output ensures schema compliance, not factual accuracy.

"""STREAMING RESPONSES"""
# Normal API call waits for the complete response.
# Streaming provides incremental text as Claude generates it.

# with client.messages.stream(
#     model=model,
#     max_tokens=500,
#     messages=[
#         {
#             "role": "user",
#             "content": "Explain machine learning in detail"
#         }
#     ]
# ) as stream:

#     for text in stream.text_stream:

#         print(text, end="", flush=True)

# print()

# stream.text_stream provides generated text chunks.
# get_final_message() can retrieve the complete response.
"""image input"""

# with open("image.png", "rb") as file:

#     image_data = base64.b64encode(
#         file.read()
#     ).decode("utf-8")


# response6 = client.messages.create(
#     model=model,
#     max_tokens=500,

#     messages=[
#         {
#             "role": "user",

#             "content": [

#                 {
#                     "type": "image",

#                     "source": {
#                         "type": "base64",
#                         "media_type": "image/png",
#                         "data": image_data
#                     }
#                 },

#                 {
#                     "type": "text",
#                     "text": "Explain what is present in this image."
#                 }

#             ]
#         }
#     ]
# )

# print(get_text(response6))

"""PDF PROCESSING USING FILES API"""
# Step 1: Upload PDF to Anthropic.

# with open("BNeeraj_Resume.pdf", "rb") as file:

#     uploaded_file = client.files.upload(
#         file=(
#             "BNeeraj_Resume.pdf",
#             file,
#             "application/pdf"
#         )
#     )

# Step 2: Use uploaded file in Messages API.

# response7 = client.messages.create(
#     model=model,
#     max_tokens=1000,

#     messages=[
#         {
#             "role": "user",

#             "content": [

#                 {
#                     "type": "document",

#                     "source": {
#                         "type": "file",
#                         "file_id": uploaded_file.id
#                     }
#                 },

#                 {
#                     "type": "text",
#                     "text": "Extract all technical skills from this resume."
#                 }

#             ]
#         }
#     ]
# )

# print(get_text(response7))

"""FUNCTION CALLING / TOOL USE"""
# Step 1: Define a tool schema.

# weather_tool = {
#     "name": "get_weather",

#     "description": "Get current weather for a given location",

#     "input_schema": {

#         "type": "object",

#         "properties": {

#             "location": {
#                 "type": "string",
#                 "description": "Name of the city"
#             }

#         },

#         "required": ["location"]
#     }
# }


# Step 2: Create actual Python function.

# def get_weather(location: str):

#     # Example data for learning.
#     # Replace with an actual weather API later.

#     return {
#         "location": location,
#         "temperature": "25°C",
#         "condition": "Sunny"
#     }


# Step 3: Send tool request and execute tool calls.

# messages = [
#     {
#         "role": "user",
#         "content": "What is the weather in Delhi?"
#     }
# ]

# while True:

#     response8 = client.messages.create(
#         model=model,
#         max_tokens=1000,
#         messages=messages,
#         tools=[weather_tool]
#     )

#     # Check whether Claude wants to use a tool.

#     if response8.stop_reason != "tool_use":

#         print("Claude:", get_text(response8))
#         break

#     # Preserve Claude's complete tool-use response.
#     messages.append({
#         "role": "assistant",
#         "content": response8.content
#     })

#     tool_results = []

#     # Find each requested tool call.

#     for block in response8.content:

#         if block.type == "tool_use":

#             print("Function:", block.name)
#             print("Arguments:", block.input)

#             if block.name == "get_weather":

#                 result = get_weather(**block.input)

#             else:

#                 result = {"error": "Unknown tool"}

#             # Return tool execution result to Claude.

#             tool_results.append({

#                 "type": "tool_result",

#                 "tool_use_id": block.id,

#                 "content": json.dumps(result)

#             })

#     # Send tool results as a user message.

#     messages.append({
#         "role": "user",
#         "content": tool_results
#     })

""" ERROR HANDLING"""

# try:

#     response9 = client.messages.create(
#         model=model,
#         max_tokens=300,

#         messages=[
#             {
#                 "role": "user",
#                 "content": "Explain Python"
#             }
#         ]
#     )

#     print(get_text(response9))

# except anthropic.APIConnectionError as e:

#     print("Connection error:", e)

# except anthropic.RateLimitError as e:

#     print("Rate limit exceeded:", e)

# except anthropic.APIStatusError as e:

#     print("API status error:", e.status_code)
#     print(e.message)

# except anthropic.APIError as e:

#     print("Anthropic API error:", e)
