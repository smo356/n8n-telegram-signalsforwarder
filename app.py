import asyncio
from pyrogram import Client, filters
import requests
import os

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
SESSION = "userbot"
N8N_URL = os.getenv("N8N_WEBHOOK_URL")

app = Client(SESSION, api_id=API_ID, api_hash=API_HASH)

def serialize_message(msg):
    """Convertit toutes les infos du message en JSON propre."""

    data = {
        "message_id": msg.id,
        "chat": {
            "id": msg.chat.id,
            "title": msg.chat.title,
            "username": msg.chat.username,
            "type": msg.chat.type,
        },
        "date": msg.date.isoformat(),
        "text": msg.text if msg.text else None,
        "caption": msg.caption if msg.caption else None,
        "from_user": None,
        "via_bot": None,
        "reply_to": None,
        "media": {},
        "service": {},
        "entities": [],
        "raw_json": msg.__dict__,
    }

    # Auteur
    if msg.from_user:
        data["from_user"] = {
            "id": msg.from_user.id,
            "first_name": msg.from_user.first_name,
            "last_name": msg.from_user.last_name,
            "username": msg.from_user.username,
            "is_bot": msg.from_user.is_bot,
        }

    # Via bot
    if msg.via_bot:
        data["via_bot"] = {
            "id": msg.via_bot.id,
            "username": msg.via_bot.username,
        }

    # Réponse à un message
    if msg.reply_to_message:
        data["reply_to"] = {
            "message_id": msg.reply_to_message.id,
            "from_user": {
                "id": msg.reply_to_message.from_user.id if msg.reply_to_message.from_user else None,
                "username": msg.reply_to_message.from_user.username if msg.reply_to_message.from_user else None,
            },
            "text": msg.reply_to_message.text if msg.reply_to_message.text else None,
            "caption": msg.reply_to_message.caption if msg.reply_to_message.caption else None,
        }

    # Entities (liens, mentions, hashtags, etc.)
    if msg.entities:
        for e in msg.entities:
            data["entities"].append({
                "type": e.type,
                "offset": e.offset,
                "length": e.length,
                "url": e.url
            })

    # Si c'est un forward
    if msg.forward_date:
        data["forward"] = {
            "date": msg.forward_date.isoformat(),
            "from_chat": msg.forward_from_chat.title if msg.forward_from_chat else None,
            "from_user": msg.forward_from.first_name if msg.forward_from else None,
        }

    # Types de médias
    if msg.photo:
        data["media"]["photo"] = True
    if msg.video:
        data["media"]["video"] = True
    if msg.audio:
        data["media"]["audio"] = True
    if msg.document:
        data["media"]["document"] = True
    if msg.voice:
        data["media"]["voice"] = True
    if msg.sticker:
        data["media"]["sticker"] = msg.sticker.emoji
    if msg.animation:
        data["media"]["animation"] = True

    # Service messages: utilisateur ajouté, titre changé, etc.
    if msg.new_chat_members:
        data["service"]["new_chat_members"] = [u.id for u in msg.new_chat_members]
    if msg.left_chat_member:
        data["service"]["left_chat_member"] = msg.left_chat_member.id
    if msg.new_chat_title:
        data["service"]["new_chat_title"] = msg.new_chat_title
    if msg.new_chat_photo:
        data["service"]["new_chat_photo"] = True
    if msg.delete_chat_photo:
        data["service"]["delete_chat_photo"] = True
    if msg.pinned_message:
        data["service"]["pinned_message"] = msg.pinned_message.id

    return data

@app.on_message(filters.channel | filters.group | filters.private)
async def listener(client, message):
    data = serialize_message(message)

    print(f"Message reçu dans {message.chat.title or message.chat.id}")

    try:
        requests.post(N8N_URL, json=data)
    except Exception as e:
        print("Erreur en envoyant vers n8n:", e)

app.run()
