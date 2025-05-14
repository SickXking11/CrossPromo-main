from pyrogram import Client, filters
import datetime
import time
from ..database import db
from .. import ADMINS
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from ..utils import broadcast_messages, temp
import asyncio

@Client.on_message(filters.command("broadcast") & filters.user(ADMINS) & filters.reply)
async def verupikkals(bot, message):
    users = await db.get_all_users()
    b_msg = message.reply_to_message
    sts = await message.reply_text(
        text='Broadcasting your messages...'
    )
    start_time = time.time()
    total_users = await db.total_users_count()
    done = 0
    blocked = 0
    deleted = 0
    failed = 0
    skip_u = 0 if len(message.command) == 1 else int(message.text.split(" ", 1)[1])
    success = 0
    skipped = 0
    last_update_time = time.time()
    async for user in users:
        if done < skip_u:
            skipped += 1
            done += 1
            continue
        pti, sh = await broadcast_messages(int(user['id']), b_msg)
        if pti:
            success += 1
        elif pti == False:
            if sh == "Blocked":
                blocked += 1
            elif sh == "Deleted":
                deleted += 1
            else:
                failed += 1
        done += 1
        current_time = time.time()
        if current_time - last_update_time >= 5:
            try:
                await sts.edit(f"Broadcast in progress:\n\nTotal Users {total_users}\nCompleted: {done} / {total_users}\nSuccess: {success}\nBlocked: {blocked}\nDeleted: {deleted}\nFailed: {failed}")
                last_update_time = current_time
            except:
                pass
    total_users -= skipped
    done -= skipped
    time_taken = datetime.timedelta(seconds=int(time.time() - start_time))
    await sts.edit(f"Broadcast Completed:\nCompleted in {time_taken} seconds.\n\nTotal Users {total_users}\nCompleted: {done} / {total_users}\nSuccess: {success}\nBlocked: {blocked}\nDeleted: {deleted}\nFailed: {failed}")
