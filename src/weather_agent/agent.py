"""LangChain-агент з tool погоди та обгортка для бота."""

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from weather_agent.config import DEFAULT_MODEL, require_gemini_key
from weather_agent.prompts import get_system_prompt
from weather_agent.weather import get_weather

_agent_executor = None


def _get_agent_executor():
    """Лінива ініціалізація агента (потрібен GEMINI_API_KEY)."""
    global _agent_executor
    if _agent_executor is None:
        api_key = require_gemini_key()

        # Налаштування моделі Gemini
        model = ChatGoogleGenerativeAI(
            model=DEFAULT_MODEL,
            google_api_key=api_key,
            temperature=0,
        )

        # Список інструментів нашого агента
        tools = [get_weather]

        # Створюємо агента з системним промптом
        _agent_executor = create_agent(
            model,
            tools=tools,
            system_prompt=get_system_prompt(),
        )
    return _agent_executor


def ask_agent(user_text: str) -> str:
    """Відправляє запит користувача агенту."""
    if not user_text or not user_text.strip():
        return "Напишіть назву міста, щоб я міг дати пораду щодо одягу."

    try:
        executor = _get_agent_executor()
        # agent expects messages similar to chat models
        result = executor.invoke({"messages": [{"role": "user", "content": user_text.strip()}]})
        
        # create_agent returns a dict with 'messages' key containing the conversation
        messages = result.get("messages", [])
        if not messages:
            return "Вибачте, не вдалося сформувати відповідь."
        
        # Get the last message (agent's response)
        last_msg = messages[-1]
        
        # Extract content from the message
        if hasattr(last_msg, "content"):
            content = last_msg.content
        elif isinstance(last_msg, dict) and "content" in last_msg:
            content = last_msg["content"]
        else:
            return "Вибачте, не вдалося сформувати відповідь."
        
        if isinstance(content, str) and content.strip():
            return content.strip()
        
        return "Вибачте, не вдалося сформувати відповідь."

    except Exception as e:
        return f"Виникла технічна помилка: {e!s}. Спробуйте пізніше."