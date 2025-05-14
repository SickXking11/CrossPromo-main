import subprocess
import json

from pyrogram import Client, filters
import sys, os 
from .. import ADMINS
from pyrogram.errors import ChatAdminRequired, FloodWait 
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.types import ChatJoinRequest
from pyrogram.errors.exceptions.bad_request_400 import MessageTooLong, PeerIdInvalid
from ..database import db, Media, get_file_details, get_search_results, find_gfilter, get_gfilters, req_db
from ..utils import temp, get_size, is_requested
        
@Client.on_message(filters.command('update') & filters.user(ADMINS))
async def git_update(bot, event):
    try:

        git_output = subprocess.check_output(['git', 'pull'], stderr=subprocess.STDOUT, universal_newlines=True)

        update = await event.reply(f'<pre>{git_output}</pre>')
        if "Already up to date" in update.text.strip():
            return
        restart_message = await update.reply("<code>Bᴏᴛ Rᴇsᴛᴀʀᴛɪɴɢ...</code>")
        os.execl(sys.executable, sys.executable, '-m', 'CrossBot')
    except subprocess.CalledProcessError as e:
        await event.reply(f'Git pull failed:\n{e.output}')
    except Exception as e:
        await event.reply(f'Error occurred during update: {str(e)}')
        
@Client.on_message(filters.command("setr") & filters.user(ADMINS))
async def add_fsub_chats(bot, m):
    if len(m.command) == 1:
        return await m.reply("Send Command With Force Sub Channel Id Like /set_sub -100123456789")
    raw_id = m.text.split(" ", 1)[1]
    if temp.AUTH_CHANNEL:
        await m.reply("already a channel saved, please remove it /del_sub")
    try:
        chat = await bot.get_chat(int(raw_id))
    except ChatAdminRequired:
        return await m.reply("Channel Parameter Invalid. Iam Not Having Full Admin Rights In Your Channel. Please Add Admin With Full Admin Permeation")
    except PeerIdInvalid:
        return await m.reply("Bot Is Not Added In This Channel. Please Add With Full Admin Permeation")
    except Exception as e:
        return await m.reply(f'Error {e}')
    try:
        link = (await bot.create_chat_invite_link(chat_id=int(chat.id), creates_join_request=True)).invite_link
    except Exception as e:
        print(e)
        link = "None"
    await db.update_loadout('channel', chat.id, bot.me.id)
    await req_db.delete_all_reqs()
    temp.AUTH_CHANNEL = chat.id
    bot.join_link = link
    text = f"Success Fully Added:\n\nchat id: {chat.id}\nchat name: {chat.title}\nchat link: {link}"
    return await m.reply(text=text, disable_web_page_preview=True)
        
@Client.on_message(filters.command("delr") & filters.user(ADMINS))
async def del_fsub_chats(bot, m):
    if not temp.AUTH_CHANNEL:
        return await m.reply("No channel is currently set.")
    old_channel_id = temp.AUTH_CHANNEL
    old_channel_name = (await bot.get_chat(int(old_channel_id))).title
    temp.AUTH_CHANNEL = None
    bot.join_link = None
    await db.update_loadout('channel', None, bot.me.id)
    await req_db.delete_all_reqs()
    text = f"Successfully removed the fsub channel:\n\nChat ID: {old_channel_id}\nChat Name: {old_channel_name}"
    return await m.reply(text=text, disable_web_page_preview=True)
    
@Client.on_message(filters.command("viewr") & filters.user(ADMINS))
async def get_fsub_chats(bot, m):
    if not temp.AUTH_CHANNEL:
        await m.reply_text("No fsub channel found in the database.", quote=True)
        return
    try:
        chat = await bot.get_chat(int(temp.AUTH_CHANNEL))
        count = await req_db.get_all_req_count()
        link = bot.join_link or "No invite link available"
        
        text = (
            f"Current subscription channel:\n\n"
            f"Chat ID: {chat.id}\n"
            f"Chat Name: {chat.title}\n"
            f"Chat Link: {link}\n"
            f"Total Requests: {count}"
        )
        await m.reply_text(text, disable_web_page_preview=True, quote=True)
    except Exception as e:
        await m.reply_text(f"An error occurred: {str(e)}", quote=True)
