"""FAQ store and simple intent matcher for WhatsApp attendant demo."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


@dataclass
class FaqItem:
    id: str
    question: str
    answer: str
    keywords: list[str]
    tags: list[str]


FAQ_DB: list[FaqItem] = [
    FaqItem(
        id="horario",
        question="Qual o horario de atendimento?",
        answer="Atendemos de segunda a sexta, das 9h as 18h (horario de Brasilia).",
        keywords=["horario", "funcionamento", "aberto", "atende"],
        tags=["faq", "suporte"],
    ),
    FaqItem(
        id="preco",
        question="Quanto custa o servico?",
        answer="Temos planos a partir de R$ 97/mes. Posso te enviar a tabela completa.",
        keywords=["preco", "valor", "custo", "quanto", "plano"],
        tags=["faq", "vendas"],
    ),
    FaqItem(
        id="prazo",
        question="Qual o prazo de entrega?",
        answer="A implementacao padrao leva de 5 a 10 dias uteis apos aprovacao do escopo.",
        keywords=["prazo", "entrega", "demora", "quando fica pronto"],
        tags=["faq", "projeto"],
    ),
    FaqItem(
        id="suporte",
        question="Como funciona o suporte?",
        answer="Suporte via WhatsApp e email, com SLA de resposta em ate 4 horas uteis.",
        keywords=["suporte", "ajuda", "problema", "nao funciona"],
        tags=["faq", "suporte"],
    ),
    FaqItem(
        id="pagamento",
        question="Quais formas de pagamento?",
        answer="Aceitamos PIX, cartao de credito e boleto bancario.",
        keywords=["pagamento", "pagar", "pix", "cartao", "boleto"],
        tags=["faq", "financeiro"],
    ),
]


class IntentEngine:
    """Lightweight intent matcher — production version uses NLP/LLM."""

    def __init__(self, faqs: list[FaqItem], handoff_keywords: list[str], min_confidence: float = 0.55):
        self.faqs = faqs
        self.handoff_keywords = [normalize(k) for k in handoff_keywords]
        self.min_confidence = min_confidence

    def match(self, message: str) -> dict:
        text = normalize(message)

        if not text:
            return self._result("unknown", 0.0, None, handoff=False)

        if any(re.search(rf"\b{re.escape(keyword)}\b", text) for keyword in self.handoff_keywords):
            return self._result("handoff_request", 1.0, None, handoff=True)

        best: FaqItem | None = None
        best_score = 0.0

        for faq in self.faqs:
            score = self._score(text, faq)
            if score > best_score:
                best_score = score
                best = faq

        if best and best_score >= self.min_confidence:
            return self._result(best.id, best_score, best, handoff=False)

        return self._result("unknown", best_score, best, handoff=best_score < 0.35)

    def _score(self, text: str, faq: FaqItem) -> float:
        keyword_hits = sum(1 for kw in faq.keywords if kw in text)
        if keyword_hits:
            return min(0.55 + keyword_hits * 0.15, 1.0)

        question_words = [w for w in normalize(faq.question).split() if len(w) > 3]
        overlap = sum(1 for word in question_words if word in text)
        if overlap >= 2:
            return min(0.5 + overlap * 0.1, 0.9)
        return 0.0

    def _result(self, intent: str, confidence: float, faq: FaqItem | None, handoff: bool) -> dict:
        return {
            "intent": intent,
            "confidence": round(confidence, 2),
            "answer": faq.answer if faq and not handoff else None,
            "faq_id": faq.id if faq else None,
            "handoff": handoff,
        }
