from app.db.models import ChatMessage
from app.repositories.chat_messages import ChatMessagesRepository
from app.services.openrouter_client import OpenRouterClient


class ChatUseCase:
    """Business logic for talking to the LLM and persisting the dialogue."""

    def __init__(
        self,
        messages: ChatMessagesRepository,
        openrouter: OpenRouterClient,
    ) -> None:
        self._messages = messages
        self._openrouter = openrouter

    async def ask(
        self,
        user_id: int,
        prompt: str,
        system: str | None = None,
        max_history: int = 10,
        temperature: float = 0.7,
    ) -> str:
        # Build the message context for the model.
        llm_messages: list[dict[str, str]] = []
        if system:
            llm_messages.append({"role": "system", "content": system})

        history = await self._messages.get_last_n(user_id, max_history)
        for msg in history:
            llm_messages.append({"role": msg.role, "content": msg.content})

        llm_messages.append({"role": "user", "content": prompt})

        # Persist the user's prompt before calling the external service.
        await self._messages.add(user_id=user_id, role="user", content=prompt)

        # Call the LLM.
        answer = await self._openrouter.chat(llm_messages, temperature=temperature)

        # Persist the assistant's answer.
        await self._messages.add(user_id=user_id, role="assistant", content=answer)

        return answer

    async def history(self, user_id: int, limit: int = 50) -> list[ChatMessage]:
        return await self._messages.get_last_n(user_id, limit)

    async def clear_history(self, user_id: int) -> int:
        return await self._messages.clear_for_user(user_id)
