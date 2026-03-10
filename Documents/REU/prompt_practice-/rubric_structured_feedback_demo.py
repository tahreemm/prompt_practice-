import os
import textwrap
from dataclasses import dataclass
from typing import Any, Dict, List, Literal

import json
from dotenv import load_dotenv
from openai import OpenAI

"""
Core idea: structured outputs (JSON) + rubrics.

This script shows how to:
- define a simple rubric for grading a short answer,
- ask the model to return JSON following that rubric,
- parse and pretty‑print the structured result.

Students are expected to:
- edit the rubric (criteria, scales, descriptions),
- edit the student answer,
- observe how reliably the model follows the requested JSON format.
"""


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class RubricConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.2


def call_openai(messages: List[dict], config: RubricConfig) -> str:
    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )
    return response.choices[0].message.content or ""


def build_rubric_prompt(rubric_text: str, question: str, student_answer: str) -> List[dict]:
    """
    Wrap a natural‑language rubric into a JSON‑focused grading task.

    rubric_text: human‑readable description of criteria and scales.
    question: the original question posed to the student.
    student_answer: the student's response.
    """
    system_prompt = textwrap.dedent(
        """
        You are a strict but fair grader.

        You will be given:
        - a QUESTION,
        - a STUDENT_ANSWER,
        - and a RUBRIC that defines how to grade.

        Your job is to:
        1) apply the rubric carefully, and
        2) return ONLY a JSON object (no extra text) with this shape:

        {
          "scores": {
            "<criterion_name>": <integer score>,
            ...
          },
          "total_score": <integer>,
          "max_score": <integer>,
          "feedback": {
            "overall": "<short overall feedback>",
            "<criterion_name>": "<1-2 sentence comment>"
          }
        }

        Do not include any Markdown. Do not include explanations outside JSON.
        """
    ).strip()

    user_prompt = textwrap.dedent(
        f"""
        RUBRIC:
        {rubric_text}

        QUESTION:
        \"\"\"{question}\"\"\"

        STUDENT_ANSWER:
        \"\"\"{student_answer}\"\"\"

        Now grade the answer using the rubric and return ONLY the JSON object.
        """
    ).strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]


def safe_parse_json(text_response: str) -> Dict[str, Any]:
    """
    Best‑effort JSON parsing.

    Students will often see the model produce almost‑JSON or extra text.
    This helper lets them observe when / why parsing fails.
    """
    try:
        return json.loads(text_response)
    except json.JSONDecodeError:
        print("WARNING: Model response was not valid JSON. Raw text:")
        print("-" * 40)
        print(text_response)
        print("-" * 40)
        return {}


def pretty_print_result(result: Dict[str, Any]) -> None:
    if not result:
        print("No structured result to display (parse failed).")
        return

    print("=" * 40)
    print("STRUCTURED RUBRIC RESULT")
    print("=" * 40)

    scores = result.get("scores", {})
    total = result.get("total_score")
    max_score = result.get("max_score")
    feedback = result.get("feedback", {})

    print("\nScores by criterion:")
    for criterion, score in scores.items():
        print(f"- {criterion}: {score}")

    print(f"\nTotal: {total} / {max_score}")

    print("\nFeedback:")
    overall = feedback.get("overall")
    if overall:
        print(f"- Overall: {overall}")
    for criterion, comment in feedback.items():
        if criterion == "overall":
            continue
        print(f"- {criterion}: {comment}")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Demo: rubric-based grading with structured JSON output.\n"
            "Students should modify the rubric and student answer and observe "
            "how reliably the model follows the requested JSON format."
        )
    )
    parser.add_argument(
        "--question",
        type=str,
        default="Explain what overfitting is in machine learning.",
        help="The question posed to the student.",
    )
    parser.add_argument(
        "--student-answer",
        type=str,
        default=(
            "Overfitting is when a model memorizes the training data and "
            "does not generalize well to new data."
        ),
        help="The student's answer you want to grade.",
    )
    parser.add_argument(
        "--rubric",
        type=str,
        default=textwrap.dedent(
            """
            Criteria (0–2 points each, max 6):
            - definition: correctly describes overfitting as fitting noise/idiosyncrasies
              in the training data rather than the underlying pattern.
            - generalization: mentions poor performance on unseen / test data.
            - explanation: clarity and completeness of the explanation in 2–3 sentences.
            """
        ).strip(),
        help="Natural-language rubric describing criteria and scoring.",
    )

    args = parser.parse_args()

    model_env = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    config = RubricConfig(model=model_env)  # type: ignore[arg-type]

    messages = build_rubric_prompt(args.rubric, args.question, args.student_answer)
    text_response = call_openai(messages, config)

    result = safe_parse_json(text_response)
    pretty_print_result(result)


if __name__ == "__main__":
    main()

