#!/usr/bin/env python3
"""Study Quiz App — powered by Claude claude-opus-4-6"""

import json
import anthropic

client = anthropic.Anthropic()


def generate_questions(topic: str) -> list[dict]:
    """Ask Claude to generate 10 questions and answers on the given topic."""
    print(f"\nGenerating 10 questions on: {topic!r} ...\n")

    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=(
            "You are an expert tutor. When given a study topic you produce exactly "
            "10 quiz questions with clear, concise answers. "
            "Respond ONLY with a valid JSON array (no markdown fences) where each "
            "element is an object with keys \"question\" and \"answer\"."
        ),
        messages=[
            {
                "role": "user",
                "content": f"Topic: {topic}\n\nGenerate 10 quiz questions and answers.",
            }
        ],
    )

    # Extract the text block (thinking blocks come first)
    raw = next(b.text for b in response.content if b.type == "text")
    return json.loads(raw)


def evaluate_answer(question: str, correct_answer: str, user_answer: str) -> dict:
    """Ask Claude to grade the user's answer and explain if wrong."""
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        thinking={"type": "adaptive"},
        system=(
            "You are a strict but encouraging tutor grading a student's answer. "
            "Respond ONLY with a valid JSON object (no markdown fences) with keys:\n"
            "  \"correct\": true or false\n"
            "  \"explanation\": if correct, a short positive confirmation; "
            "if wrong, explain WHY it is wrong and HOW to get the right answer."
        ),
        messages=[
            {
                "role": "user",
                "content": (
                    f"Question: {question}\n"
                    f"Correct answer: {correct_answer}\n"
                    f"Student's answer: {user_answer}\n\n"
                    "Grade the student's answer."
                ),
            }
        ],
    )

    raw = next(b.text for b in response.content if b.type == "text")
    return json.loads(raw)


def run_quiz(topic: str) -> None:
    questions = generate_questions(topic)

    score = 0
    total = len(questions)

    print("=" * 60)
    print(f"  STUDY QUIZ — {topic.upper()}")
    print(f"  {total} questions  |  type your answer and press Enter")
    print("=" * 60)

    for i, qa in enumerate(questions, 1):
        print(f"\nQ{i}/{total}: {qa['question']}")
        user_answer = input("Your answer: ").strip()

        if not user_answer:
            user_answer = "(no answer)"

        result = evaluate_answer(qa["question"], qa["answer"], user_answer)

        if result["correct"]:
            score += 1
            print(f"  ✓  Correct! {result['explanation']}")
        else:
            print(f"  ✗  Incorrect.")
            print(f"     {result['explanation']}")
            print(f"     Correct answer: {qa['answer']}")

    # Final summary
    print("\n" + "=" * 60)
    pct = round(score / total * 100)
    print(f"  FINAL SCORE: {score}/{total}  ({pct}%)")
    if pct == 100:
        print("  Perfect score — excellent work!")
    elif pct >= 70:
        print("  Good job! Review the questions you missed to reinforce the material.")
    else:
        print("  Keep studying — you'll get there! Focus on the explanations above.")
    print("=" * 60)


def main() -> None:
    print("\n=== Study Quiz App (powered by Claude) ===")
    print("Enter a study topic and get 10 questions with instant feedback.\n")

    while True:
        topic = input("Enter study topic (or 'quit' to exit): ").strip()
        if topic.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not topic:
            print("Please enter a topic.")
            continue

        try:
            run_quiz(topic)
        except json.JSONDecodeError as exc:
            print(f"Error parsing Claude's response: {exc}")
        except anthropic.APIError as exc:
            print(f"API error: {exc}")

        print()
        again = input("Start another quiz? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
