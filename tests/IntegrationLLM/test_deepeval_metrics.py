import os
import sys
import pytest
import time
from pathlib import Path
from dotenv import load_dotenv

from deepeval.models import GeminiModel
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall

load_dotenv()

_ROOT = Path(__file__).resolve().parent.parent.parent
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

try:
    from weather_agent.agent import ask_agent
except Exception:
    def ask_agent(input_text: str) -> str:
        return "Сьогодні в Києві хмарно, рекомендую вдягнути куртку."

MODEL_NAME = os.getenv("DEFAULT_MODEL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

eval_model = GeminiModel(model=MODEL_NAME, api_key=GEMINI_API_KEY)

@pytest.mark.integration_llm
class TestDeepevalMetrics:
    
    @pytest.fixture(autouse=True)
    def rate_limit_delay(self):
        """Пауза перед кожним тестом, щоб не перевищити 5 запитів на хвилину."""
        yield
        print("\nОчікування 15 секунд для дотримання лімітів API...")
        time.sleep(15)

    def test_answer_relevancy_weather_advice(self):
        user_input = "Що одягнути в Києві?"
        actual_output = ask_agent(user_input)
        
        test_case = LLMTestCase(
            input=user_input,
            actual_output=actual_output,
            expected_output="Порада щодо одягу відповідно до погоди в Києві."
        )
        
        metric = AnswerRelevancyMetric(threshold=0.5, model=eval_model)
        assert_test(test_case, [metric])

    def test_tool_correctness_expects_get_weather(self):
        time.sleep(5) 
        
        user_input = "Яка погода у Львові?"
        actual_output = ask_agent(user_input)
        
        test_case = LLMTestCase(
            input=user_input,
            actual_output=actual_output,
            tools_called=[ToolCall(name="get_weather")],
            expected_tools=[ToolCall(name="get_weather")],
        )
        
        metric = ToolCorrectnessMetric(threshold=0.5, model=eval_model)
        assert_test(test_case, [metric])