##import require libraries
from google import genai 
from google.genai import types
from google.genai import errors
from dotenv import load_dotenv
from pydantic import BaseModel
import os
##loads enviroment variables
load_dotenv()
##creating genai client to send requests
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
##defining model usage for learning  
models="gemini-3.5-flash-lite"
"""----LLM Request llm Response----"""

# response1 = client.interactions.create(
#     model=models,
#     input="what is capital of india"
# )

# print(ressponse1) #gets data in as multiple fields
# print(response1.output_text) #gets exact text response 

"""----generating new content----"""
# res2=client.models.generate_content(
#     model=models,
#     contents="explain python in simple words"
# )
# print(res2.text) #gets generated text
"""----Prompts----"""
# response3=client.interactions.create(
#     model=models,
#     #system prompt
#     system_instruction="your are a professional python tutor and explain topics in simpler words for easy understandings",
#     #user prompt
#     input="explain python decorators"
# )
# print(response3.output_text)
"""----Generate parameters----"""
# response4=client.models.generate_content(
#     model=models,
#     contents="what is AI?",
#     config=types.GenerateContentConfig(
#         temperature=0.2,
#         top_k=3,
#         #top_p=0.8
#         max_output_tokens=40
#     )
# )
# print(response4.text)
"""----Chat history----"""
"""1st way"""
## First conversation
# response5 = client.interactions.create(
#     model="gemini-3.8-flash",
#     input="My name is Neeraj."
# )

# print(response5.output_text)

## Second conversation
# response6 = client.interactions.create(
#     model="gemini-3.8-flash",
#     input="What is my name?",
#     previous_interaction_id=response6.id
# )

# print(response6.output_text)
"""2nd way"""
""" role : user sent to gemini and stored in history and model sent response and stored in history {roles:user,model-not predefined they are parameter}"""
# history=[]
# while True:
#     user=input("You: ")
#     if user.lower()=="exit":
#         break
#     history.append({
#         "role":"user",
#         "parts":[{"text":user}]
#     }
#     )
#     res=client.models.generate_content(
#         model=models,
#         contents=history,
#         config=types.GenerateContentConfig(max_output_tokens=30)
#     )
#     print("AI: ",{res.text})
#     history.append({
#             "role":"model",
#             "parts":[{"text":res.text}]
#         }
#     )

"""----Structured Json Output----"""
##create class for Structure
# class Resume(BaseModel):
#     name:str
#     skills:str
#     Experience:int

# response7=client.interactions.create(
#     model=models,
#     input="""
#     Analyse this resume:
#     Bevara Neeraj Kumar.
#     Skills: Python, Java, SQL.
#     Experience: Fresher.
#     """,
#     response_format={
#         "type":"text",
#         "mime_type":"application/json",
#         "schema":Resume.model_json_schema()
#     }
# )
# print(response7.output_text)

"""template for structured output---for production and better use this template----
class MySchema(BaseModel):
    ...

response = client.models.generate_content(
    model=models,
    contents=prompt,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=MySchema
    )
)

data = MySchema.model_validate_json(response.text)

"""

"""----Streaming----"""
# response8=client.interactions.create(
#     model=models,
#     input="what is machine learning??",
#     stream=True
# )
# for event in response8:
#     if event.event_type=="step.delta":
#         if hasattr(event.delta,"text"):
#             print(event.delta.text,end="",flush=True)
# print() 

"""----Multimodal inputs – Images, PDFs and audio----"""
##pdf retrival 
# upload=client.files.upload(
#     file="BNeeraj_Resume.pdf"
# )
# response9=client.models.generate_content(
#     model=models,
#     contents=["extract the skills from resume",upload]
# )
# print(response9.text)

""" for image template ----
from google.genai import types

with open("image.png", "rb") as file:
    image_bytes = file.read()

response = client.models.generate_content(
    model="gemini-3.8-flash",

    contents=[
        "Explain what is present in this image.",

        types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/png"
        )
    ]
)

print(response.text)
"""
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
#     }
# }


# # Actual Python function
# def get_weather(location: str):
#     return {
#         "location": location,
#         "temperature": "25°C",
#         "condition": "Sunny"
#     }


# # Step 1: Send the user query
# response = client.interactions.create(
#     model=models,
#     input="What is the weather in Delhi?",
#     tools=[weather_tool]
# )


# # Step 2: Collect function results
# function_results = []

# for step in response.steps:

#     if step.type == "function_call":
#         print("Function called:", step.name)
#         print("Arguments:", step.arguments)

#         # Execute the requested Python function
#         if step.name == "get_weather":
#             result = get_weather(**step.arguments)

#             function_results.append({
#                 "type": "function_result",
#                 "call_id": step.id,
#                 "name": step.name,
#                 "result": result
#             })


# # Step 3: Send results back to Gemini
# if function_results:

#     follow_up = client.interactions.create(
#         model=models,
#         previous_interaction_id=response.id,
#         input=function_results,
#         tools=[weather_tool]
#     )

#     # Step 4: Print Gemini's final response
#     print("Final Answer:")
#     print(follow_up.output_text)

# else:
#     print(response.output_text)


"""----error handling----"""
# try:

#     response = client.interactions.create(
#         model="gemini-3.8-flash",
#         input="Explain Python"
#     )

#     print(response.output_text)

# except errors.APIError as e:

#     print("Gemini API error:", e)

# except Exception as e:

#     print("Unexpected error:", e)

"""----aynchronous requests----"""
import asyncio

async def ask_gemini():

    response = await client.aio.models.generate_content(
        model="gemini-3.8-flash",
        contents="Explain asynchronous programming"
    )

    print(response.text)


asyncio.run(ask_gemini())