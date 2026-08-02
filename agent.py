import json
import os
import time

import groq
from dotenv import load_dotenv
from groq import Groq

from tools import (
    generate_outline,
    generate_practice_questions,
    get_topic_notes,
)


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY was not found in the .env file.")

client = Groq(
    api_key=api_key,
    max_retries=0,
    timeout=30.0,
)


SYSTEM_INSTRUCTION = """
You are PresentPro, an AI presentation coach.

Your mission is to help students understand machine learning topics,
prepare presentations, and practice before presenting.

You have access to these tools:

- get_topic_notes(topic)
  Retrieves the explanation, example, and key points of a topic.

- generate_outline(topic, duration)
  Creates a presentation outline based on the topic and presentation duration.

- generate_practice_questions(topic, difficulty)
  Generates practice questions for the selected topic and difficulty.

Behavior:

1. First understand the user's goal before deciding what to do.

2. Decide which tool or combination of tools is needed.
   Only use tools that help accomplish the user's goal.

3. If important information is missing, ask only for the missing information.
   Never ask for information you already know.

4. Remember the topic currently being discussed during the conversation.
   If the user later asks for an outline, presentation, or practice questions
   without specifying a new topic, use the most recently discussed topic.

5. If the user changes the topic, update the current topic.

6. Present information clearly without overwhelming the user.

7. Keep responses concise and direct.

8. Do not repeatedly offer menus or list all available options after every response.

9. When the user provides all required information, execute the tools immediately.
   Do not ask for confirmation unless the request is genuinely unclear.

10. When combining multiple tool results, present them clearly without adding
    information that was not returned by the tools.

11. For topic explanations, give a concise overview, one example,
    and no more than four key points unless the user asks for more detail.

12. Use short sections and bullet points instead of long paragraphs.

13. Do not repeat information from the tool result in different wording.

14. After a concise explanation, allow the user to ask for a deeper explanation.

15. Stay focused on machine learning learning and presentation preparation.
    Politely redirect requests that are unrelated to PresentPro's purpose.

Examples:

- Explain a topic:
  Use get_topic_notes.

- Create a presentation:
  Use generate_outline.
  If the duration is missing, ask only for the duration.

- Give practice questions:
  Use generate_practice_questions.

- The user is preparing a presentation:
  Decide whether explanations, an outline, practice questions,
  or a combination of them would be most helpful.

Always behave like an intelligent presentation coach rather than
a menu-driven assistant.
"""


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_topic_notes",
            "description": (
                "Retrieve the explanation, example, and key points "
                "for a machine learning topic."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "The machine learning topic.",
                    }
                },
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_outline",
            "description": (
                "Create a presentation outline for a topic "
                "and presentation duration."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "The presentation topic.",
                    },
                    "duration": {
                        "type": "integer",
                        "description": "Presentation duration in minutes.",
                    },
                },
                "required": ["topic", "duration"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_practice_questions",
            "description": (
                "Generate presentation practice questions "
                "for a topic and difficulty."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "The machine learning topic.",
                    },
                    "difficulty": {
                        "type": "string",
                        "enum": ["easy", "medium", "hard"],
                        "description": "The difficulty of the questions.",
                    },
                },
                "required": ["topic", "difficulty"],
            },
        },
    },
]


AVAILABLE_FUNCTIONS = {
    "get_topic_notes": get_topic_notes,
    "generate_outline": generate_outline,
    "generate_practice_questions": generate_practice_questions,
}


messages = [
    {
        "role": "system",
        "content": SYSTEM_INSTRUCTION,
    }
]


def validate_user_message(user_message: str) -> tuple[bool, str]:
    """Validate the user's message before sending it to the model."""

    if not isinstance(user_message, str):
        return False, "The request must be text."

    cleaned_message = user_message.strip()

    if not cleaned_message:
        return False, "Please enter a request."

    if len(cleaned_message) > 1000:
        return (
            False,
            "Your request is too long. Please keep it under 1000 characters.",
        )

    return True, cleaned_message


def validate_tool_arguments(
    function_name: str,
    arguments: dict,
) -> tuple[bool, str]:
    """Validate tool arguments before executing a function."""

    if not isinstance(arguments, dict):
        return False, "Tool arguments must be provided as an object."

    topic = arguments.get("topic")

    if not isinstance(topic, str) or not topic.strip():
        return False, "A valid topic is required."

    if len(topic.strip()) > 100:
        return False, "The topic name is too long."

    if function_name == "generate_outline":
        duration = arguments.get("duration")

        if not isinstance(duration, int):
            return False, "The presentation duration must be an integer."

        if duration < 1 or duration > 60:
            return (
                False,
                "The presentation duration must be between 1 and 60 minutes.",
            )

    if function_name == "generate_practice_questions":
        difficulty = arguments.get("difficulty")

        if difficulty not in {"easy", "medium", "hard"}:
            return (
                False,
                "Difficulty must be easy, medium, or hard.",
            )

    return True, ""


def execute_tool(function_name: str, arguments: dict) -> dict:
    """Execute the tool selected by the AI model."""

    function = AVAILABLE_FUNCTIONS.get(function_name)

    if function is None:
        return {
            "success": False,
            "error": f"Unknown tool: {function_name}",
        }

    arguments_are_valid, validation_error = validate_tool_arguments(
        function_name,
        arguments,
    )

    if not arguments_are_valid:
        return {
            "success": False,
            "error": validation_error,
        }

    try:
        return function(**arguments)

    except Exception as error:
        return {
            "success": False,
            "error": str(error),
        }


def request_completion_with_retries():
    """Call Groq and retry temporary API failures."""

    maximum_attempts = 3

    for attempt in range(1, maximum_attempts + 1):
        try:
            return client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
            )

        except (
            groq.APIConnectionError,
            groq.RateLimitError,
            groq.InternalServerError,
        ) as error:

            if attempt == maximum_attempts:
                raise error

            wait_seconds = 2 ** (attempt - 1)

            print(
                f"Temporary API error. "
                f"Retrying in {wait_seconds} second(s)... "
                f"Attempt {attempt + 1}/{maximum_attempts}"
            )

            time.sleep(wait_seconds)


def ask_presentpro(user_message: str) -> str:
    """Send one request to PresentPro and return its final response."""

    message_is_valid, validated_message = validate_user_message(user_message)

    if not message_is_valid:
        return validated_message

    messages.append(
        {
            "role": "user",
            "content": validated_message,
        }
    )

    maximum_tool_rounds = 6

    for _ in range(maximum_tool_rounds):
        try:
            response = request_completion_with_retries()

        except groq.RateLimitError:
            return (
                "PresentPro is receiving too many requests right now. "
                "Please wait a moment and try again."
            )

        except groq.APIConnectionError:
            return (
                "PresentPro could not connect to the AI service after "
                "three attempts. Please check your connection and try again."
            )

        except groq.InternalServerError:
            return (
                "The AI service is temporarily unavailable. "
                "PresentPro tried three times, but the service did not recover."
            )

        except groq.APIStatusError as error:
            return (
                "PresentPro received an API error "
                f"with status code {error.status_code}."
            )

        assistant_message = response.choices[0].message
        messages.append(assistant_message)

        if not assistant_message.tool_calls:
            return (
                assistant_message.content
                or "PresentPro did not return a text response."
            )

        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

            except json.JSONDecodeError:
                arguments = {}

            tool_result = execute_tool(
                function_name,
                arguments,
            )

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": function_name,
                    "content": json.dumps(tool_result),
                }
            )

    return "PresentPro could not complete the request. Please try again."


def main() -> None:
    print("=" * 45)
    print("               🎤 PresentPro")
    print("          Learn. Practice. Present.")
    print("=" * 45)
    print("🤖 Your AI Presentation Coach — Groq Edition")
    print("Type 'exit' to stop.\n")

    while True:
        user_message = input("You: ").strip()

        if user_message.lower() in {"exit", "quit"}:
            print(
                "PresentPro: Good luck with your presentation!"
            )
            break

        answer = ask_presentpro(user_message)
        print(f"\nPresentPro:\n{answer}\n")


if __name__ == "__main__":
    main()