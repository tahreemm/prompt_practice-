## 4. New lab scripts for the one‑week experience

This branch adds four focused scripts, each aligned with a core learning goal.

### 4.1 Clear task + role prompts (`role_and_task_prompts_demo.py`)

- **Concepts**:
  - Explicitly describe the **role** (tutor, grader, explainer, etc.).
  - Clearly state the **task** (what to do with the student's work).
  - Include the student's work as a distinct block of input.
- **Run**:
  ```bash
  python role_and_task_prompts_demo.py \
    --role "a patient CS tutor who explains step by step" \
    --task "Evaluate the student's explanation for clarity and correctness, then give 2 suggestions." \
    --student-input "Your student's answer here..."
  ```
- **What students should do**:
  - Change just the `--role` argument (e.g., “strict grader”, “supportive peer”) and observe tone changes.
  - Change the `--task` to ask for different output formats (bullets, numbered steps, short vs long).
  - Swap `--student-input` between multiple answers and see how the same role + task handles them.

### 4.2 Structured outputs + rubrics (`rubric_structured_feedback_demo.py`)

- **Concepts**:
  - Turn vague grading into an explicit **rubric** (criteria, scale, descriptions).
  - Ask the model to return a **JSON object** that follows that rubric.
  - Parse and pretty‑print scores and feedback.
- **Run**:
  ```bash
  python rubric_structured_feedback_demo.py \
    --question "Explain what overfitting is in machine learning." \
    --student-answer "Your student's answer here..."
  ```
- **What students should do**:
  - Edit the default rubric (add/remove criteria, change 0–2 scale, change descriptions).
  - Intentionally make the rubric more detailed and see if outputs become more consistent.
  - Break the JSON format on purpose (e.g., ask for extra fields) and observe when parsing fails.

### 4.3 Simple multi‑turn conversation (`multi_turn_tutor_demo.py`)

- **Concepts**:
  - Understand the `messages` list: `system` vs `user` vs `assistant`.
  - See how conversation history shapes later answers.
  - Use a tutor persona focused on a specific topic.
- **Run**:
  ```bash
  python multi_turn_tutor_demo.py --topic "big-O time complexity"
  ```
  Then type questions at the `You:` prompt. Type `exit` or `quit` to stop.
- **What students should do**:
  - Ask a sequence of related questions and see if the model remembers earlier details.
  - Change the `--topic` (e.g., “probability”, “binary search”, “ethics in AI”) and observe examples.
  - Edit the tutor guidelines in `build_system_prompt` to make the tutor more/less Socratic, verbose, or strict.

### 4.4 Reflection on failure modes (`reflection_failure_modes_demo.py`)

- **Concepts**:
  - Treat model outputs as **hypotheses**, not ground truth.
  - Identify common failure modes: hallucination, overconfidence, missing caveats, ignoring instructions.
  - Use a second call to **critique and revise** the first answer.
- **Run**:
  ```bash
  python reflection_failure_modes_demo.py \
    --question "Explain whether we can always trust a model's answer about the performance of a new ML algorithm."
  ```
- **What students should do**:
  - Replace the `--question` with topics that might trigger uncertainty (future predictions, specific research results, etc.).
  - Compare the initial answer and the self‑critique: where does the model admit issues?
  - Propose prompt changes (e.g., “if unsure, say so and suggest ways to verify”) and test whether they reduce overconfidence.



