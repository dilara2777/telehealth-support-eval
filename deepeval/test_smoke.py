from deepeval import assert_test
from deepeval.test_case import LLMTestCase, SingleTurnParams
from deepeval.metrics import GEval
from deepeval.models import OllamaModel

judge = OllamaModel(model="llama3.1:8b")

def test_smoke_judge():
    correctness = GEval(
        name="Correctness",
        criteria="Determine whether the actual output helpfully answers the input question and directs the user to reschedule through the secure account or support, without requesting sensitive information.",
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        model=judge,
        threshold=0.5,
    )
    test_case = LLMTestCase(
        input="How do I reschedule my appointment?",
        actual_output="You can reschedule your appointment in your secure account under Appointments, or by calling our support team. Please have your appointment details ready.",
    )
    assert_test(test_case, [correctness])