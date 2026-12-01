"""Grade three short answers with Claude as the judge.

Needs: pip install "tinyevals[anthropic]" and ANTHROPIC_API_KEY set. This calls the API.
"""

from tinyevals import Case, llm_judge, print_table, run
from tinyevals.adapters.anthropic import anthropic_judge

cases = [
    Case(id="capital", input="What is the capital of Australia?", expected="Canberra"),
    Case(
        id="boiling",
        input="At what temperature does water boil at sea level?",
        expected="100 °C / 212 °F",
    ),
    Case(id="photosynthesis", input="In one sentence, what is photosynthesis?"),
]

# The "system" under test. Here it's canned answers; in real use it would call your model.
answers = {
    "What is the capital of Australia?": "Sydney.",
    "At what temperature does water boil at sea level?": "100 degrees Celsius.",
    "In one sentence, what is photosynthesis?": "Plants use sunlight, water and CO2 to make glucose and release oxygen.",
}

grader = llm_judge(
    rubric="The answer is factually correct and directly answers the question.",
    judge=anthropic_judge(model="claude-opus-5-5", max_tokens=1024),
)



def system(question: str) -> str:
    return answers[question]


print_table(run(system, cases, grader))
