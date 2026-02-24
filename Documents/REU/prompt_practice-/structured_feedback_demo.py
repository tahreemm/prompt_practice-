import json
import os
from dataclasses import dataclass
from typing import Dict, List, Literal, TypedDict

from dotenv import load_dotenv
from openai import OpenAI


"""
Structured JSON exercise.

This script shows how to:
- send more complex, multi-part instructions to the LLM,
- require that the response be valid JSON,
- parse the JSON into Python data structures,
- do a small amount of post-processing.
"""


load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


ModelName = Literal["gpt-4o-mini", "gpt-4o", "o3-mini"]


@dataclass
class StructuredConfig:
    model: ModelName = "gpt-4o-mini"
    temperature: float = 0.1


class FeedbackItem(TypedDict):
    aspect: str
    rating: int  # 1–5
    comment: str


class FeedbackJSON(TypedDict):
    overall_score: int
    difficulty_level: Literal["easy", "medium", "hard"]
    main_misconception: str
    feedback_items: List[FeedbackItem]
    suggested_next_question: str


def call_openai_json(prompt: str, config: StructuredConfig) -> str:
    """
    Call the OpenAI chat API and *ask very strongly* for strict JSON.

    We also add a final 'assistant' message with a JSON schema-like hint,
    which often helps the model stay in JSON mode.
    """
    system = (
        "You are an automated grader that returns ONLY valid JSON. "
        "Do not include any explanation outside the JSON object. "
        "Do not use markdown formatting. Do not include backticks."
    )

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": prompt},
    ]

    response = client.chat.completions.create(
        model=config.model,
        messages=messages,
        temperature=config.temperature,
    )

    content = response.choices[0].message.content or ""
    return content.strip()


def build_instruction(question: str, student_answer: str) -> str:
    """
    Build a complex instruction that asks the model to analyse a student's
    reasoning and respond ONLY in JSON with a fixed schema.
    """
    template = f"""
You will receive:
- a question,
- a student's answer.

Your task:
1. Analyse the student's reasoning and correctness.
2. Identify the *main* misconception, if any.
3. Provide targeted feedback on several aspects.
4. Propose one good next question to continue practice.

Important:
- Your ENTIRE reply must be a single JSON object.
- Do NOT include any text before or after the JSON.
- Do NOT wrap the JSON in backticks or markdown.
- Use only double quotes for JSON strings.

The JSON object MUST have exactly these fields:
- "overall_score": integer from 0 to 100
- "difficulty_level": one of "easy", "medium", "hard"
- "main_misconception": string (can be empty if none)
- "feedback_items": array of objects, each with:
    - "aspect": string label (e.g., "logic", "calculation", "explanation")
    - "rating": integer 1–5 (5 is best)
    - "comment": short string with adaptive feedback
- "suggested_next_question": string with a follow-up question

Here is the data:

QUESTION:
{question}

STUDENT_ANSWER:
{student_answer}
"""
    return template.strip()


def parse_feedback_json(raw_content: str) -> FeedbackJSON:
    """
    Parse the JSON string from the model, with basic error handling.
    """
    try:
        data = json.loads(raw_content)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Model did not return valid JSON. Raw content was:\n{raw_content}"
        ) from exc

    # Minimal structural checks. For a teaching exercise you can make
    # this stricter if desired.
    required_keys = {
        "overall_score",
        "difficulty_level",
        "main_misconception",
        "feedback_items",
        "suggested_next_question",
    }
    missing = required_keys - set(data.keys())
    if missing:
        raise ValueError(f"JSON is missing keys: {missing}\nFull JSON: {data}")

    # Type assertions for MyPy/IDE help; at runtime this is just a cast.
    return data  # type: ignore[return-value]


def summarise_feedback(feedback: FeedbackJSON) -> Dict[str, object]:
    """
    Example of post-processing: compute some simple statistics and a
    short textual summary of the JSON content.
    """
    items = feedback["feedback_items"]
    n_items = len(items)
    avg_rating = (
        sum(item["rating"] for item in items) / n_items if n_items else 0.0
    )

    # Collect aspects that scored low (<= 3) as targets for remediation.
    weak_aspects = [item["aspect"] for item in items if item["rating"] <= 3]

    summary = {
        "overall_score": feedback["overall_score"],
        "difficulty_level": feedback["difficulty_level"],
        "average_aspect_rating": round(avg_rating, 2),
        "number_of_feedback_items": n_items,
        "weak_aspects": weak_aspects,
        "main_misconception": feedback["main_misconception"],
        "suggested_next_question": feedback["suggested_next_question"],
    }
    return summary


def run_demo() -> None:
    """
    Run the whole pipeline:
    - build instruction
    - call the model
    - parse JSON
    - print both raw JSON and processed summary
    """
    question = (
        "A fair six-sided die is rolled twice. "
        "What is the probability that the sum of the two rolls is 9?"
    )
    student_answer = (
        "There are 6 outcomes for each roll, so 12 outcomes total. "
        "Only (4,5) and (5,4) give 9, so probability is 2/12 = 1/6."
    )

    config = StructuredConfig(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini")  # type: ignore[arg-type]
    )

    instruction = build_instruction(question, student_answer)
    raw_json_str = call_openai_json(instruction, config)

    print("=== Raw JSON from model ===")
    print(raw_json_str)
    print()

    feedback = parse_feedback_json(raw_json_str)
    summary = summarise_feedback(feedback)

    print("=== Processed summary ===")
    # Pretty-print the processed summary for human inspection.
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run_demo()

