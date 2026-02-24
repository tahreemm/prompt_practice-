# Prompt Engineering Practice Exercise

This small project is designed as an exercise for undergraduate research students
who are learning how to call the OpenAI API and experiment with classic
prompting techniques, especially around **logical reasoning** and
**adaptive feedback**.

The main script, `prompt_techniques_demo.py`, shows how to connect to the API
and run the same kind of task using different prompting styles.

## 1. Setup

1. **Create and activate a virtual environment** (optional but recommended):

   ```bash
   cd prompt_practice-
   python -m venv .venv
   source .venv/bin/activate  # on macOS / Linux
   .venv\Scripts\activate     # on Windows
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Set your OpenAI API key** (the key should NOT be committed to git):

   ```bash
   export OPENAI_API_KEY="sk-your-key-here"   # macOS / Linux
   setx OPENAI_API_KEY "sk-your-key-here"    # Windows (PowerShell)
   ```

   Alternatively, you can place the key in a `.env` file and load it with
   `python-dotenv` if you wish to extend the script.

## 2. Running the demos

The main script exposes several prompting techniques via a command‑line flag:

```bash
python prompt_techniques_demo.py --technique zero-shot
python prompt_techniques_demo.py --technique role
python prompt_techniques_demo.py --technique few-shot
python prompt_techniques_demo.py --technique cot
python prompt_techniques_demo.py --technique critique
```

You can also use the short `-t` flag, for example:

```bash
python prompt_techniques_demo.py -t cot
```

By default the script uses the `gpt-4o-mini` model. You can override this using:

```bash
export OPENAI_MODEL="gpt-4o"
```

## 3. Prompting techniques illustrated

- **Zero-shot prompting (`zero-shot`)**  
  - A single user prompt describes the task (e.g., checking a student’s math
    answer and giving feedback).  
  - No examples are provided; the model must infer the pattern from the
    instruction alone.

- **Role prompting (`role`)**  
  - A `system` message assigns the model the role of an *experienced tutor* who
    explains reasoning clearly and gives adaptive feedback.  
  - Students can edit the role description and observe how the behavior changes.

- **Few-shot prompting (`few-shot`)**  
  - The script provides a couple of example Q&A pairs with labels like
    `correct` / `incorrect`, then asks the model to label a new case.  
  - This shows how examples steer the model toward a consistent output format.

- **Chain-of-thought prompting (`cot`)**  
  - The instructions explicitly ask the model to *reason step by step* on a
    probability question before giving the final answer.  
  - Students can compare this with zero‑shot behavior and see the difference in
    reasoning detail.

- **Critique‑and‑revise prompting (`critique`)**  
  - First, the model produces an explanation.  
  - Then a second prompt asks it to critique that explanation and rewrite a
    better version.  
  - This pattern is useful for improving feedback quality and encouraging
    self‑reflection.

## 4. Suggested student exercises

Here are some ways students can extend the code:

- **Change the domain**  
  - Replace the math / logic examples with topics from your course (e.g.,
    data structures, proofs, or ethics scenarios).

- **Compare techniques**  
  - Run the same underlying question across `zero-shot`, `few-shot`, and
    `cot` prompts and compare:  
    - correctness of the answer,  
    - clarity of the reasoning,  
    - usefulness of feedback.

- **Design new prompts**  
  - Add a new function (e.g., `demo_self_consistency`) that samples multiple
    answers and asks the model to reconcile them.  
  - Add a prompt that generates *only* structured JSON feedback and then parse
    it in Python.

Students should read and modify `prompt_techniques_demo.py` directly to gain
hands‑on understanding of how small changes in prompts affect model behavior.

