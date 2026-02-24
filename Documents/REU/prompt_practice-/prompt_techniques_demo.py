import os
import textwrap
from dataclasses import dataclass
from typing import List, Literal
from dotenv import load_dotenv
from openai import OpenAI


"""
Small exercise script to demonstrate different prompting techniques
using the OpenAI API.

Students can:
- read each demo_* function
- run them from the command line
- modify the prompts and inspect how behavior changes
"""

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class DemoConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.2


def call_openai(messages: List[dict], config: DemoConfig) -> str:
    """
    Thin wrapper around the OpenAI chat.completions API.
    """
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )
    return response.choices[0].message.content or ""


def demo_zero_shot(config: DemoConfig) -> str:
    """
    Zero-shot prompting:
    We simply state the task with no examples.
    """
    user_prompt = textwrap.dedent(
        """
        A student solved this math word problem:

        Problem: John has 3 red apples and buys 4 more green apples.
        Then he eats 2 apples. How many apples does he have now?

        Student answer: "John has 3 apples because he ate some."

        1. Decide if the student's answer is correct or incorrect.
        2. Explain your reasoning step by step.
        3. Give one short, friendly sentence of feedback to the student.
        """
    ).strip()

    messages = [
        {"role": "user", "content": user_prompt},
    ]
    return call_openai(messages, config)


def demo_role_prompting(config: DemoConfig) -> str:
    """
    Role prompting:
    We explicitly assign the model a role and behavior.
    """
    system_prompt = textwrap.dedent(
        """
        You are an experienced tutor who explains reasoning clearly
        and gives adaptive feedback suitable for first-year undergraduates.
        Always:
        - briefly restate the student's goal,
        - show your reasoning,
        - end with 1–2 concrete suggestions for improvement.
        """
    ).strip()

    user_prompt = textwrap.dedent(
        """
        Evaluate this argument for logical validity and provide feedback:

        Premise 1: All birds can fly.
        Premise 2: Penguins are birds.
        Conclusion: Therefore, penguins can fly.

        1. Is the conclusion logically valid given the premises?
        2. Is the conclusion factually correct in the real world?
        3. Give brief feedback to the student on how to improve such arguments.
        """
    ).strip()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_openai(messages, config)


def demo_few_shot(config: DemoConfig) -> str:
    """
    Few-shot prompting:
    We give a couple of labeled examples of the task we want,
    then ask the model to perform the same pattern on a new input.
    """
    system_prompt = (
        "You evaluate student answers and assign one of three labels: "
        "`correct`, `partially-correct`, or `incorrect`. "
        "You also produce a 1–2 sentence explanation."
    )

    example_1_user = textwrap.dedent(
        """
        Question: What is 7 + 5?
        Student answer: 12
        """
    ).strip()

    example_1_assistant = "Label: correct\nExplanation: 7 + 5 = 12."

    example_2_user = textwrap.dedent(
        """
        Question: What is 7 + 5?
        Student answer: 10
        """
    ).strip()

    example_2_assistant = (
        "Label: incorrect\nExplanation: 7 + 5 = 12, not 10."
    )

    target_user = textwrap.dedent(
        """
        Question: What is 15 - 4?
        Student answer: 11
        """
    ).strip()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": example_1_user},
        {"role": "assistant", "content": example_1_assistant},
        {"role": "user", "content": example_2_user},
        {"role": "assistant", "content": example_2_assistant},
        {"role": "user", "content": target_user},
    ]

    return call_openai(messages, config)


def demo_chain_of_thought(config: DemoConfig) -> str:
    """
    Chain-of-thought prompting:
    We ask the model to reason step by step before giving an answer.
    """
    system_prompt = (
        "You are solving reasoning problems. "
        "First think through the problem step by step, then give the final answer."
    )

    user_prompt = textwrap.dedent(
        """
        A bag contains 3 red, 2 blue, and 5 green marbles (10 in total).
        You take one marble without looking.

        What is the probability of drawing a red marble?

        Explain your reasoning step by step, then give the final probability
        as a simplified fraction.
        """
    ).strip()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
    return call_openai(messages, config)


def demo_critique_and_revise(config: DemoConfig) -> str:
    """
    Critique-and-revise prompting:
    1) Ask the model for an initial answer
    2) Then ask it to critique and improve that answer
    """
    # Step 1: initial answer
    initial_messages = [
        {
            "role": "user",
            "content": textwrap.dedent(
                """
                Explain the difference between validity and soundness
                in deductive arguments to a first-year undergraduate.
                Keep it under 150 words.
                """
            ).strip(),
        }
    ]
    initial_answer = call_openai(initial_messages, config)

    # Step 2: critique and improve
    critique_messages = [
        {
            "role": "system",
            "content": (
                "You are a critical teaching assistant. "
                "You will see an explanation written for a student, "
                "then (1) point out issues, and (2) provide an improved version."
            ),
        },
        {
            "role": "user",
            "content": textwrap.dedent(
                f"""
                Here is the explanation written for a student:

                \"\"\"{initial_answer}\"\"\"

                1. Briefly critique this explanation for clarity, accuracy, and level.
                2. Then rewrite the explanation so it is clearer and more helpful.
                """
            ).strip(),
        },
    ]

    return call_openai(critique_messages, config)


def _print_header(title: str) -> None:
    print("=" * len(title))
    print(title)
    print("=" * len(title))


def main() -> None:
    # Allow overriding the model from environment if desired.
    model_env = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    config = DemoConfig(model=model_env)  # type: ignore[arg-type]

    import argparse

    parser = argparse.ArgumentParser(
        description="Demo various prompt engineering techniques with OpenAI."
    )
    parser.add_argument(
        "--technique",
        "-t",
        choices=[
            "zero-shot",
            "role",
            "few-shot",
            "cot",
            "critique",
        ],
        required=True,
        help=(
            "Which prompting technique to run:\n"
            "- zero-shot: direct instruction only\n"
            "- role: assign the model a tutoring role\n"
            "- few-shot: show labeled examples\n"
            "- cot: chain-of-thought reasoning\n"
            "- critique: critique-and-revise"
        ),
    )

    args = parser.parse_args()

    technique = args.technique

    if technique == "zero-shot":
        _print_header("Zero-shot prompting")
        output = demo_zero_shot(config)
    elif technique == "role":
        _print_header("Role prompting")
        output = demo_role_prompting(config)
    elif technique == "few-shot":
        _print_header("Few-shot prompting")
        output = demo_few_shot(config)
    elif technique == "cot":
        _print_header("Chain-of-thought prompting")
        output = demo_chain_of_thought(config)
    elif technique == "critique":
        _print_header("Critique-and-revise prompting")
        output = demo_critique_and_revise(config)
    else:
        raise ValueError(f"Unknown technique: {technique}")

    print()
    print(output)


if __name__ == "__main__":
    main()

