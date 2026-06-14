from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant
import asyncio
import os

# =========================
# CONFIG
# =========================

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Force Subscribe Channel ID
FORCE_CHANNEL = int(os.getenv("FORCE_CHANNEL"))

# File Store Channel ID
STORE_CHANNEL = int(os.getenv("STORE_CHANNEL"))

# Channel Link
CHANNEL_LINK = os.getenv("CHANNEL_LINK")

# Auto Delete Time (10 Minutes)
AUTO_DELETE_TIME = 600

# =========================
# BOT CLIENT
# =========================

app = Client(
    "FileStoreBot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# =========================
# CHECK SUBSCRIPTION
# =========================

async def is_joined(user_id):
    try:
        member = await app.get_chat_member(
            FORCE_CHANNEL,
            user_id
        )

        return member.status not in [
            "left",
            "kicked"
        ]

    except UserNotParticipant:
        return False

    except Exception:
        return False

# =========================
# AUTO DELETE
# =========================

async def delete_after(file_msg, warn_msg):
    await asyncio.sleep(AUTO_DELETE_TIME)

    try:
        await file_msg.delete()
    except:
        pass

    try:
        await warn_msg.delete()
    except:
        pass

# =========================
# START COMMAND
# =========================

@app.on_message(filters.command("start"))
async def start_handler(client, message):

    user_id = message.from_user.id

    # File Link Open
    if len(message.command) > 1:

        try:
            file_id = int(message.command[1])

            if not await is_joined(user_id):

                buttons = InlineKeyboardMarkup(
                    [
                        [
                            InlineKeyboardButton(
                                "📢 Join Channel",
                                url=CHANNEL_LINK
                            )
                        ],
                        [
                            InlineKeyboardButton(
                                "🔄 Try Again",
                                callback_data=f"check_{file_id}"
                            )
                        ]
                    ]
                )

                await message.reply_text(
                    "⚠️ Join our channel first to access this file.",
                    reply_markup=buttons
                )
                return

            sent = await client.copy_message(
                chat_id=message.chat.id,
                from_chat_id=STORE_CHANNEL,
                message_id=file_id
            )

            warn = await message.reply_text(
                "⚠️ This file will be deleted within 10 minutes.\n\n"
                "Please forward it to Saved Messages."
            )

            asyncio.create_task(
                delete_after(sent, warn)
            )

        except Exception:
            await message.reply_text(
                "❌ File not found."
            )

    else:

        await message.reply_text(
            "📂 Send me a file.\n\n"
            "I will generate a shareable link."
        )

# =========================
# TRY AGAIN BUTTON
# =========================

@app.on_callback_query(filters.regex(r"check_(\d+)"))
async def check_join_callback(client, query):

    user_id = query.from_user.id
    file_id = int(query.data.split("_")[1])

    if not await is_joined(user_id):

        buttons = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "📢 Join Channel",
                        url=CHANNEL_LINK
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🔄 Try Again",
                        callback_data=f"check_{file_id}"
                    )
                ]
            ]
        )

        await query.message.edit_text(
            "❌ You haven't joined the channel yet.",
            reply_markup=buttons
        )

        return

    try:

        sent = await client.copy_message(
            chat_id=query.message.chat.id,
            from_chat_id=STORE_CHANNEL,
            message_id=file_id
        )

        warn = await query.message.reply_text(
            "⚠️ This file will be deleted within 10 minutes.\n\n"
            "Please forward it to Saved Messages."
        )

        asyncio.create_task(
            delete_after(sent, warn)
        )

        await query.message.delete()

    except Exception:

        await query.answer(
            "File not found!",
            show_alert=True
        )

# =========================
# STORE FILE
# =========================

@app.on_message(
    filters.private &
    (
        filters.document |
        filters.video |
        filters.audio |
        filters.photo
    )
)
async def store_file(client, message):

    user_id = message.from_user.id

    if not await is_joined(user_id):

        buttons = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton(
                        "📢 Join Channel",
                        url=CHANNEL_LINK
                    )
                ],
                [
                    InlineKeyboardButton(
                        "🔄 Try Again",
                        callback_data="check_0"
                    )
                ]
            ]
        )

        await message.reply_text(
            "⚠️ Please join our channel first.",
            reply_markup=buttons
        )

        return

    stored = await message.copy(
        STORE_CHANNEL
    )

    bot_username = (
        await client.get_me()
    ).username

    link = (
        f"https://t.me/"
        f"{bot_username}"
        f"?start={stored.id}"
    )

    await message.reply_text(
        "✅ File Stored Successfully!\n\n"
        f"🔗 {link}"
    )

# =========================
# RUN BOT
# =========================

print("Bot Started...")

app.run()
