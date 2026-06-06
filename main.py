"""WhatsApp virtual attendant — sample webhook and conversation flow."""

from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel, Field

from intent_engine import FAQ_DB, IntentEngine

load_dotenv()

HANDOFF_KEYWORDS = os.getenv("HANDOFF_KEYWORDS", "atendente,humano,pessoa").split(",")
MIN_CONFIDENCE = float(os.getenv("MIN_CONFIDENCE", "0.55"))
MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"

engine = IntentEngine(FAQ_DB, HANDOFF_KEYWORDS, MIN_CONFIDENCE)

app = FastAPI(
    title="WhatsApp Virtual Attendant Sample",
    description="Sample bot with FAQ, intent matching and human handoff.",
    version="1.0.0",
)

conversations: dict[str, dict] = {}
handoff_queue: list[dict] = []


class WhatsAppMessage(BaseModel):
    from_number: str = Field(..., examples=["+5511999999999"])
    message: str = Field(..., min_length=1, max_length=1000)
    contact_name: str | None = None


class BotReply(BaseModel):
    conversation_id: str
    reply: str
    intent: str
    confidence: float
    handoff: bool
    routed_to_human: bool
    timestamp: str


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "integration": "whatsapp-business-api",
        "mode": "mock" if MOCK_MODE else "live",
        "active_conversations": len(conversations),
        "handoff_queue": len(handoff_queue),
    }


@app.get("/faq")
def list_faq() -> dict:
    return {
        "items": [
            {"id": f.id, "question": f.question, "answer": f.answer, "tags": f.tags}
            for f in FAQ_DB
        ]
    }


@app.get("/handoff/queue")
def get_handoff_queue() -> dict:
    return {"count": len(handoff_queue), "items": handoff_queue}


@app.post("/webhook/whatsapp", response_model=BotReply)
def whatsapp_webhook(payload: WhatsAppMessage) -> BotReply:
    """Simulates incoming WhatsApp Business API webhook."""
    conv_id = payload.from_number
    conv = conversations.setdefault(
        conv_id,
        {"messages": [], "handoff_active": False, "contact_name": payload.contact_name},
    )

    conv["messages"].append({"role": "user", "text": payload.message, "at": _now()})

    if conv["handoff_active"]:
        reply = "Sua mensagem foi encaminhada ao atendente humano. Aguarde um momento."
        routed = True
        intent, confidence, handoff = "human_active", 1.0, True
    else:
        result = engine.match(payload.message)
        intent = result["intent"]
        confidence = result["confidence"]
        handoff = result["handoff"]

        if handoff:
            conv["handoff_active"] = True
            routed = True
            handoff_queue.append(
                {
                    "conversation_id": conv_id,
                    "contact_name": payload.contact_name,
                    "last_message": payload.message,
                    "reason": "user_request" if intent == "handoff_request" else "low_confidence",
                    "at": _now(),
                }
            )
            reply = (
                "Entendi. Vou te conectar com um atendente humano agora. "
                "Por favor, aguarde alguns instantes."
            )
        elif result["answer"]:
            routed = False
            reply = result["answer"]
        else:
            routed = False
            reply = (
                "Nao encontrei uma resposta exata. Posso te ajudar com horarios, precos, "
                "prazos, suporte ou pagamento. Se preferir, digite *atendente*."
            )

    conv["messages"].append({"role": "bot", "text": reply, "at": _now()})

    return BotReply(
        conversation_id=conv_id,
        reply=reply,
        intent=intent,
        confidence=confidence,
        handoff=handoff,
        routed_to_human=routed,
        timestamp=_now(),
    )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
