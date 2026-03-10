import os
import textwrap
from dataclasses import dataclass
from typing import List, Literal

from dotenv import load_dotenv
from openai import OpenAI

"""
Core idea: clear task + role prompts.

This script is intentionally simple. It lets students:
- specify a ROLE (tutor, grader, explainer, etc.)
- specify a TASK (what to do with the student's work)
- specify a short STUDENT_INPUT (their own example)

The goal is to see how small changes in role / task / audience / constraints
change the model's behavior.

Suggested experiments are documented in the README.
"""


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class RoleTaskConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.4


def call_openai(messages: List[dict], config: RoleTaskConfig) -> str:
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )
    return response.choices[0].message.content or ""


def build_messages(role: str, task_instruction: str, student_input: str) -> List[dict]:
    """
    Construct messages that make the ROLE and TASK explicit.

    role: who the model should pretend to be (e.g. "patient CS1 tutor")
    task_instruction: what to do (e.g. "explain this code example to a beginner")
    student_input: the student's work / question / answer
    """
    system_prompt = textwrap.dedent(
        f"""
        You are {role}.

        Always:
        - follow the task instructions exactly,
        - keep explanations concise but clear,
        - adapt your language to a first-year undergraduate,
        - avoid assuming knowledge not given in the prompt.
        """
    ).strip()

    user_prompt = textwrap.dedent(
        f"""
        TASK:
        {task_instruction}

        STUDENT_INPUT:
        \"\"\"{student_input}\"\"\"
        """
    ).strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Experiment with clear role + task prompts.\n"
            "Students should edit the ROLE, TASK, and STUDENT_INPUT arguments "
            "to see how behavior changes."
        )
    )
    parser.add_argument(
        "--role",
        type=str,
        default="a patient CS tutor who explains step by step",
        help="Who the model should pretend to be (e.g. 'strict logic grader').",
    )
    parser.add_argument(
        "--task",
        type=str,
        default=(
            "Evaluate the student's explanation for clarity and correctness, "
            "then give 2 specific suggestions for improvement."
        ),
        help="What you want the model to do with the student input.",
    )
    parser.add_argument(
        "--student-input",
        type=str,
        default=(
            "A loop in Python runs 10 times, so time complexity is O(10). "
            "I think that means it is constant time."
        ),
        help="Student answer / question / work you want to analyze.",
    )

    args = parser.parse_args()

    model_env = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    config = RoleTaskConfig(model=model_env)  # type: ignore[arg-type]

    messages = build_messages(args.role, args.task, args.student_input)
    output = call_openai(messages, config)

    print("=" * 40)
    print("ROLE AND TASK PROMPT DEMO")
    print("=" * 40)
    print()
    print(output)


if __name__ == "__main__":
    main()

