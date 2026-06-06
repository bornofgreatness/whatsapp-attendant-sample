# Atendente Virtual WhatsApp — Sample de Portfólio

Demo de bot para WhatsApp com FAQ, NLP/intenções e escalonamento para humano.

## O que mostrar ao cliente

1. **Screenshot:** abra `portfolio-demo.html` no navegador (simula conversa real no WhatsApp).
2. **Demo terminal:** rode `python run_demo.py` e envie o output.
3. **API interativa:** rode `uvicorn main:app --reload` e abra `/docs`.

## Como rodar

```bash
cd whatsapp-attendant-sample
pip install -r requirements.txt
copy .env.example .env
python run_demo.py
```

API local:

```bash
uvicorn main:app --reload
```

Docs: http://127.0.0.1:8000/docs

## Fluxo

```
WhatsApp → Webhook → Motor de intenção/FAQ → Resposta automática
                                          ↘ Handoff humano (fila)
```

## Endpoints

| Método | Rota | Função |
|--------|------|--------|
| GET | `/health` | Status do bot |
| GET | `/faq` | Lista FAQs configuradas |
| GET | `/handoff/queue` | Fila de atendimento humano |
| POST | `/webhook/whatsapp` | Recebe mensagem e responde |

## Cenários testados no demo

- Pergunta FAQ → resposta automática
- Pergunta sobre preço → resposta da base
- "Falar com atendente" → handoff humano
- Mensagem após handoff → encaminhada ao humano

## Texto para anexar na proposta Workana

> Anexo sample de Atendente Virtual WhatsApp: FAQ + NLP + handoff para humano, pronto para integrar com WhatsApp Business API. Posso adaptar FAQs, regras de escalonamento e painel admin ao fluxo do seu negócio.
