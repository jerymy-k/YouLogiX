import re
from collections.abc import AsyncGenerator

import httpx
from fastapi import Depends

from app.core.config import Settings, get_settings
from app.modules.chatbot.mapper import to_chat_response
from app.modules.chatbot.repository import LLMClient
from app.modules.chatbot.schemas import ChatRequest, ChatResponse

CONTEXT = """[Contexte YouExpress] Société marocaine de livraison de colis. \
Statuts dans l'ordre : créé (demande enregistrée), collecté (récupéré chez l'expéditeur), \
en stock (dans notre entrepôt), en transit (en route vers la ville), livré (remis au destinataire). \
Priorité : normale ou urgente. Ne jamais inventer de numéro de colis ou de date.

Question du client : """

PLACEHOLDERS = {
    "Customer Support Hours": "du lundi au samedi, 9h-18h",
    "Customer Support Phone Number": "+212 5 22 00 00 00",
    "Website URL": "www.youexpress.ma",
}

UNKNOWN_PLACEHOLDER = re.compile(r"\{\{[^}]+\}\}")


def fill_placeholders(text: str) -> str:
    for key, value in PLACEHOLDERS.items():
        text = text.replace(f"{{{{{key}}}}}", value)
    return UNKNOWN_PLACEHOLDER.sub("notre service client", text)


class ChatbotService:
    def __init__(self, llm_client: LLMClient) -> None:
        self.llm_client = llm_client

    async def ask(self, data: ChatRequest) -> ChatResponse:
        reponse = await self.llm_client.chat(CONTEXT + data.question)
        return to_chat_response(data.question, fill_placeholders(reponse))


async def get_llm_client(
    settings: Settings = Depends(get_settings),
) -> AsyncGenerator[LLMClient, None]:
    async with httpx.AsyncClient(timeout=settings.LLM_TIMEOUT) as http:
        yield LLMClient(http, settings)


def get_chatbot_service(llm_client: LLMClient = Depends(get_llm_client)) -> ChatbotService:
    return ChatbotService(llm_client)
