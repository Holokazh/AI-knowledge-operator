"""Chat endpoint — exposes a single-turn LLM interaction.

Security
--------
* User input is delivered exclusively as a ``user``-role message.
  It is never interpolated into the system prompt, which is the primary
  mitigation against prompt-injection attacks.
* The response body contains only the model's text reply — no internal
  state, config values, or provider metadata is leaked.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ai_knowledge_operator.dependencies import get_llm_client
from ai_knowledge_operator.llm.client import LLMClient, Message
from ai_knowledge_operator.llm.prompts import KNOWLEDGE_ASSISTANT_SYSTEM_PROMPT

router = APIRouter(prefix="/llm", tags=["llm"])


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------


class ChatRequest(BaseModel):
    """Validated incoming payload for the chat endpoint."""

    user_message: str = Field(
        ..., min_length=1, max_length=4096, description="User question or prompt"
    )


class ChatResponse(BaseModel):
    """Structured response returned by the chat endpoint."""

    reply: str


# ---------------------------------------------------------------------------
# Endpoint
# ---------------------------------------------------------------------------


async def _build_messages(user_message: str) -> list[Message]:
    """Assemble the message list: fixed system prompt + user turn.

    The system prompt is never modified at runtime — only the user
    message changes between requests.
    """
    return [
        Message(role="system", content=KNOWLEDGE_ASSISTANT_SYSTEM_PROMPT),
        Message(role="user", content=user_message),
    ]


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    llm_client: LLMClient = Depends(get_llm_client),
) -> ChatResponse:
    """Send a question to the LLM and return its answer.

    The endpoint performs a single-turn interaction: system prompt +
    user message → model reply.  No conversation history is retained
    between requests (stateless by design at this stage).
    """
    messages = await _build_messages(request.user_message)
    reply = await llm_client.complete(messages)
    return ChatResponse(reply=reply)
