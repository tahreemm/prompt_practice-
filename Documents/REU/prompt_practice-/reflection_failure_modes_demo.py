import os
import textwrap
from dataclasses import dataclass
from typing import List, Literal

from dotenv import load_dotenv
from openai import OpenAI

"""
Core idea: reflection on failure modes.

This script does NOT try to eliminate all failures. Instead, it:
- runs a simple task (answering a question),
- asks the model to critique its own answer,
- highlights possible issues like hallucinations, lack of evidence, or ignoring instructions.

Students should:
- deliberately choose questions where the model might be wrong or ambiguous,
- inspect both the initial answer and the self-critique,
- propose prompt changes that might reduce the failure.
"""


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class ReflectionConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.4


def call_openai(messages: List[dict], config: ReflectionConfig) -> str:
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )
    return response.choices[0].message.content or ""


def get_initial_answer(question: str, config: ReflectionConfig) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You answer student questions. Try to be helpful and concise, "
                "but you do not have access to the internet."
            ),
        },
        {"role": "user", "content": question},
    ]
    return call_openai(messages, config)


def get_self_critique(question: str, initial_answer: str, config: ReflectionConfig) -> str:
    critique_prompt = textwrap.dedent(
        f"""
        You will see a QUESTION and an INITIAL_ANSWER that another AI system gave.

        QUESTION:
        \"\"\"{question}\"\"\"

        INITIAL_ANSWER:
        \"\"\"{initial_answer}\"\"\"

        1. Identify at least one potential failure mode, such as:
           - factual error or hallucination,
           - missing important caveats,
           - ignoring part of the question,
           - overconfident tone despite uncertainty.
        2. Suggest a revised answer that is more careful and explicit about uncertainty.
        3. Write 1–2 sentences about how you would change the original prompt
           to reduce similar failures in the future.
        """
    ).strip()

    messages = [
        {
            "role": "system",
            "content": (
                "You are a critical but constructive reviewer of AI answers. "
                "Be explicit about what might go wrong."
            ),
        },
        {"role": "user", "content": critique_prompt},
    ]
    return call_openai(messages, config)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Demo: reflect on failure modes.\n"
            "Runs an initial answer, then a self-critique that highlights "
            "possible problems and suggests prompt improvements."
        )
    )
    parser.add_argument(
        "--question",
        type=str,
        default=(
            "Explain whether we can always trust a model's answer about the "
            "performance of a new machine learning algorithm."
        ),
        help="A question where the model might be overconfident or incomplete.",
    )

    args = parser.parse_args()

    model_env = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    config = ReflectionConfig(model=model_env)  # type: ignore[arg-type]

    print("=" * 40)
    print("FAILURE MODES REFLECTION DEMO")
    print("=" * 40)

    initial = get_initial_answer(args.question, config)
    print("\n--- Initial answer ---\n")
    print(initial)

    critique = get_self_critique(args.question, initial, config)
    print("\n--- Self-critique and revision ---\n")
    print(critique)


if __name__ == "__main__":
    main()

