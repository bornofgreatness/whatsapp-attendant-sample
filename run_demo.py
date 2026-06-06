"""Simulate a WhatsApp conversation with FAQ + human handoff."""

from __future__ import annotations

import json
import os

os.environ.setdefault("MOCK_MODE", "true")

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

SCENARIOS = [
    ("Ola, qual o horario de atendimento?", "FAQ match"),
    ("Quanto custa?", "FAQ match"),
    ("Preciso falar com um atendente humano", "Handoff"),
    ("Meu problema ainda nao foi resolvido", "Human queue active"),
]


def send(number: str, name: str, message: str) -> dict:
    response = client.post(
        "/webhook/whatsapp",
        json={"from_number": number, "contact_name": name, "message": message},
    )
    response.raise_for_status()
    return response.json()


def main() -> None:
    number = "+5511987654321"
    name = "Cliente Demo"

    print("=== WhatsApp Virtual Attendant Sample ===\n")

    for i, (message, label) in enumerate(SCENARIOS, start=1):
        result = send(number, name, message)
        print(f"{i}) [{label}] User: {message}")
        print(f"   Bot : {result['reply']}")
        print(
            f"   Meta: intent={result['intent']} | confidence={result['confidence']} | "
            f"handoff={result['handoff']} | routed={result['routed_to_human']}\n"
        )

    queue = client.get("/handoff/queue").json()
    print("Handoff queue:")
    print(json.dumps(queue, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
