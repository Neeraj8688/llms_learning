# LLM API Learning: Google Gemini, Anthropic Claude & OpenAI

A practical learning repository covering how to integrate three major
LLM providers using Python:

-   **Google Gemini** --- `google-genai`
-   **Anthropic Claude** --- `anthropic`
-   **OpenAI** --- `openai`

The goal of this project is to understand how to send prompts, configure
model behaviour, manage conversations, receive structured responses,
stream output, work with files and images, and connect model
function-calling capabilities to Python functions.

> **Learning note:** This repository is for learning API integration.
> Model names, supported features, SDK interfaces, and pricing can
> change. Always check the provider's current documentation and the
> model's supported capabilities.

------------------------------------------------------------------------

## 1. What I learned

### Core API concepts

-   Installing and importing provider SDKs.
-   Loading API keys and configuration from environment variables using
    `python-dotenv`.
-   Creating API clients.
-   Sending LLM requests and reading generated text.
-   Using system/developer instructions and user prompts.
-   Configuring generation parameters such as temperature, top-p, top-k
    (where supported), and output-token limits.
-   Maintaining multi-turn conversations using response IDs or manually
    managed message history.
-   Requesting structured JSON output and validating it with Pydantic.
-   Streaming generated text as it arrives.
-   Sending multimodal inputs such as images and PDFs (provider/model
    support varies).
-   Understanding function calling / tool use and returning Python
    function results to the model.
-   Handling API errors, connection errors, and rate limits.
-   Making asynchronous API requests.
-   Reading token usage information where exposed by the SDK/API.

### Provider-specific topics covered

  ---------------------------------------------------------------------------------------------------------------------
  Topic             Google Gemini                        Anthropic Claude             OpenAI
  ----------------- ------------------------------------ ---------------------------- ---------------------------------
  Python SDK        `google-genai`                       `anthropic`                  `openai`

  Client            `genai.Client()`                     `Anthropic()`                `OpenAI()`

  Main text request `client.interactions.create()` or    `client.messages.create()`   `client.responses.create()`
  pattern           `client.models.generate_content()`                                

  Read generated    `response.output_text` or            Read text blocks from        `response.output_text`
  text              `response.text`                      `response.content`           

  Instructions      `system_instruction` / API-specific  `system` parameter           `instructions`
                    config                                                            

  Conversation      Interaction ID or manually supplied  Manually supply message      `previous_response_id` or
  continuity        history                              history                      manually supplied history

  Structured output JSON MIME type / response schema     JSON-schema output where     `responses.parse()` with Pydantic
                                                         supported                    or JSON schema

  Streaming         Streaming API / interaction events   `messages.stream()`          `responses.create(stream=True)`

  Tool calling      Function declarations and function   Tool-use blocks and tool     Function tools and
                    results                              results                      `function_call_output`

  Async client      SDK async support                    `AsyncAnthropic()`           `AsyncOpenAI()`
  ---------------------------------------------------------------------------------------------------------------------

The exact request and response shapes differ between providers. Do not
assume that code written for one SDK can be copied unchanged into
another.

------------------------------------------------------------------------

## 2. Technologies and libraries

-   Python 3
-   Google GenAI Python SDK
-   Anthropic Python SDK
-   OpenAI Python SDK
-   `python-dotenv` for environment variables
-   Pydantic for data validation and structured output

Install the dependencies:

``` bash
pip install google-genai anthropic openai python-dotenv pydantic
```

You can also install providers separately if you are only practising one
SDK.

------------------------------------------------------------------------

## 3. Environment variable setup

Never hardcode API keys in Python files or commit them to GitHub.

Create a file named `.env` in the project root:

``` env
# Google Gemini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_available_gemini_model

# Anthropic Claude
ANTHROPIC_API_KEY=your_anthropic_api_key
CLAUDE_MODEL=your_available_claude_model

# OpenAI
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=your_available_openai_model
```

Replace the placeholder values with your own API keys and model IDs
available to your accounts.

### Load environment variables in Python

``` python
from dotenv import load_dotenv
import os

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
openai_api_key = os.getenv("OPENAI_API_KEY")
```

Create a `.gitignore` file:

``` gitignore
.env
.venv/
venv/
myenv/
__pycache__/
*.py[cod]
```

**Important:** Commit a `.env.example` file with placeholder values if
you want to document the required variables. Never commit the real
`.env` file.

------------------------------------------------------------------------

## 4. Creating clients

### Google Gemini

``` python
from google import genai
import os

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

model = os.getenv("GEMINI_MODEL")
```

### Anthropic Claude

``` python
from anthropic import Anthropic
import os

client = Anthropic(
    api_key=os.getenv("ANTHROPIC_API_KEY")
)

model = os.getenv("CLAUDE_MODEL")
```

### OpenAI

``` python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

model = os.getenv("OPENAI_MODEL")
```

Each SDK has its own client, methods, request schema, and response
objects.

------------------------------------------------------------------------

## 5. Important differences between the providers

### A. Main API patterns

**Google Gemini**

The SDK offers more than one way to generate content. Two patterns
covered in this learning project are:

``` python
response = client.models.generate_content(
    model=model,
    contents="Explain Python in simple words"
)

print(response.text)
```

and the Interactions API pattern:

``` python
response = client.interactions.create(
    model=model,
    input="Explain Python in simple words"
)

print(response.output_text)
```

These are distinct API surfaces. Use the method and features supported
by the model and SDK version you have installed.

**Anthropic Claude**

Claude's Messages API uses a message-oriented request:

``` python
response = client.messages.create(
    model=model,
    max_tokens=300,
    messages=[
        {"role": "user", "content": "Explain Python in simple words"}
    ]
)
```

The response content is made up of content blocks. Extract text from the
text blocks rather than assuming the entire response is one string.

**OpenAI**

The Responses API is the main request pattern used in this project:

``` python
response = client.responses.create(
    model=model,
    input="Explain Python in simple words"
)

print(response.output_text)
```

### B. Conversation management

  -----------------------------------------------------------------------
  Provider                            Common learning pattern
  ----------------------------------- -----------------------------------
  Gemini                              Continue an interaction using its
                                      interaction ID, or pass
                                      conversation contents/history

  Claude                              Send the relevant prior user and
                                      assistant messages again in the
                                      `messages` list

  OpenAI                              Continue with
                                      `previous_response_id`, or pass
                                      message history
  -----------------------------------------------------------------------

Conversation state is not identical across the three APIs. For
production applications, decide how conversation history is stored,
trimmed, and associated with each user.

### C. Structured output

-   **Gemini:** Configure JSON output and a response schema using the
    supported generation configuration or Interactions API response
    format.
-   **Claude:** Use supported structured-output features and JSON schema
    configuration for models/API versions that provide them.
-   **OpenAI:** Use `client.responses.parse()` with a Pydantic model, or
    configure a JSON schema response format.

Pydantic can validate the resulting data in your Python application.
Structured output helps enforce a shape, but application-level
validation is still important.

### D. Function calling / tool use

All three providers can request that your application run a tool, but
their formats differ:

-   **Gemini:** Function declarations are supplied as tools. Your code
    reads the function call, executes the matching Python function, and
    returns a function result.
-   **Claude:** The model returns a `tool_use` content block. Your code
    executes the tool and sends a corresponding `tool_result` block.
-   **OpenAI:** The model returns a function-call output item. Your code
    executes the function and sends a `function_call_output` containing
    the matching `call_id`.

**Key concept:** The model does not automatically execute your local
Python function. Your application is responsible for validating
arguments, authorizing the action, executing the function, and returning
the result.

### E. Streaming

-   Gemini exposes streaming through its supported generation or
    interaction streaming interfaces.
-   Claude provides streaming through its Messages API streaming
    interface.
-   OpenAI Responses API supports streaming events, including text delta
    events.

Streaming is useful when you want to display generated text
progressively instead of waiting for the complete response.

### F. Multimodal inputs

The providers support different combinations of text, images, documents,
and audio, depending on the model and API:

-   Gemini: image and document inputs, plus audio-capable models and
    APIs.
-   Claude: image and document inputs for supported models and API
    features.
-   OpenAI: image and file inputs through the Responses API, plus
    separate audio and transcription APIs.

Always check the selected model's accepted input types, file-size
limits, and supported formats.

------------------------------------------------------------------------

## 6. Topics covered in this learning project

follow this steps to learn step by step.

-    Installing SDK libraries
-    Loading API keys from `.env`
-    Creating provider clients
-    Basic LLM request and response
-    System/developer instructions and user prompts
-    Generation parameters
-    Multi-turn chat and conversation history
-    Structured JSON output
-    Pydantic schema and validation
-    Streaming responses
-    PDF/document input
-    Image input
-    Function calling / tool use
-    Error handling
-    Asynchronous requests
-    Token usage information

------------------------------------------------------------------------

## 7. Suggested project structure

``` text
llm-api-learning/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
│
├── gemini/
│   └── genai_llm.py
│
├── claude/
│   └── anthropic_llm.py
│
└── openai/
    └── openai_llm.py
```

Example `requirements.txt`:

``` text
google-genai
anthropic
openai
python-dotenv
pydantic
```

Run a file from the project root:

``` bash
python gemini/genai_llm.py
python claude/anthropic_llm.py
python openai/openai_llm.py
```

------------------------------------------------------------------------

## 8. Important things to remember

1.  Keep API keys private. If a key is accidentally pushed to GitHub,
    revoke it and create a new one.
2.  API keys, model access, rate limits, and billing are
    provider-specific.
3.  A ChatGPT subscription does not automatically include OpenAI API
    credits. Check API billing separately.
4.  Do not assume every model supports every parameter or feature.
5.  Handle rate limits, timeouts, invalid requests, and provider
    outages.
6.  Validate model-generated data before using it in your application.
7.  Never execute a tool call that changes data or performs a sensitive
    action without application-side authorization and validation.
8.  Avoid sending private user documents to an API unless you have
    permission and have considered the provider's data-handling terms.
9.  Check current official documentation when upgrading SDK versions or
    changing model IDs.

------------------------------------------------------------------------

## 9. What I plan to learn next

This project establishes the foundation for building LLM-powered
applications. The next learning stage is:

1.  Embeddings and semantic similarity.
2.  Vector databases such as ChromaDB and PostgreSQL with pgvector.
3.  Document loading, chunking, and retrieval.
4.  Retrieval-Augmented Generation (RAG).
5.  RAG evaluation and retrieval improvements.
6.  Connecting LLM applications to FastAPI.
7.  Tool-using agents and multi-step workflows.

------------------------------------------------------------------------

## 10. Official documentation

-   [Google GenAI Python
    SDK](https://github.com/googleapis/python-genai)
-   [Gemini API documentation](https://ai.google.dev/gemini-api/docs)
-   [Anthropic Python
    SDK](https://github.com/anthropics/anthropic-sdk-python)
-   [Anthropic API documentation](https://docs.anthropic.com/)
-   [OpenAI Python SDK](https://github.com/openai/openai-python)
-   [OpenAI API documentation](https://platform.openai.com/docs/)
-   [OpenAI Responses API](https://platform.openai.com/docs/guides/text)
-   [OpenAI Structured
    Outputs](https://platform.openai.com/docs/guides/structured-outputs)
-   [OpenAI Function
    Calling](https://platform.openai.com/docs/guides/function-calling)

------------------------------------------------------------------------

## Summary

I practised integrating Google Gemini, Anthropic Claude, and OpenAI APIs
using Python. I learned the common LLM application workflow and the
differences in each provider's SDK, request/response formats,
conversation handling, structured output, streaming, multimodal inputs,
and tool calling.

The next step is to apply these concepts in practical applications using
embeddings, vector databases, RAG, and FastAPI.

