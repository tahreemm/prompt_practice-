import os
import textwrap
from dataclasses import dataclass
from typing import List, Literal

from dotenv import load_dotenv
from openai import OpenAI

"""
Core idea: simple multi-turn conversation.

This script runs a tiny REPL (read‑eval‑print loop) where:
- a system message sets a tutor persona,
- we keep a running `messages` history,
- the student can ask multiple follow‑up questions.

Students should:
- inspect the `messages` list while running the code,
- notice how earlier turns influence later answers,
- experiment with different system prompts and temperatures.
"""


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class TutorConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.4


def call_openai(messages: List[dict], config: TutorConfig) -> str:
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )
    return response.choices[0].message.content or ""


def build_system_prompt(topic: str) -> str:
    return textwrap.dedent(
        f"""
        You are a friendly tutor helping a first-year undergraduate learn about {topic}.

        Guidelines:
        - ask short check-for-understanding questions occasionally,
        - keep answers concise (3–6 sentences),
        - use simple language and concrete examples,
        - if the student seems confused, slow down and restate the idea.
        """
    ).strip()


def run_conversation(topic: str, config: TutorConfig) -> None:
    system_prompt = build_system_prompt(topic)
    messages: List[dict] = [{"role": "system", "content": system_prompt}]

    print("=" * 40)
    print("MULTI-TURN TUTOR DEMO")
    print("=" * 40)
    print(f"Topic: {topic}")
    print("Type 'exit' or 'quit' to stop.")
    print()

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            print("Ending conversation.")
            break

        messages.append({"role": "user", "content": user_input})
        assistant_reply = call_openai(messages, config)
        messages.append({"role": "assistant", "content": assistant_reply})

        print("\nTutor:", assistant_reply)
        print()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Interactive multi-turn tutor demo.\n"
            "Keeps conversation history in a messages list so students can "
            "see how context accumulates."
        )
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="big-O time complexity",
        help="Topic for the tutor to focus on.",
    )

    args = parser.parse_args()

    model_env = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    config = TutorConfig(model=model_env)  # type: ignore[arg-type]

    run_conversation(args.topic, config)


if __name__ == "__main__":
    main()

