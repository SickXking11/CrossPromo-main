import asyncio
import re
import ast
import math
from pyrogram.errors.exceptions.bad_request_400 import MediaEmpty, PhotoInvalidDimensions, WebpageMediaEmpty
import pyrogram
from .. import ADMINS, AUTH_USERS, AUTH_GROUPS, SINGLE_BUTTON, CUSTOM_FILE_CAPTION
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram import Client, filters, enums
from pyrogram.errors import FloodWait, UserIsBlocked, MessageNotModified, PeerIdInvalid
from ..utils import get_size, is_subscribed, temp, get_settings, save_group_settings, is_requested
from ..database import db, Media, get_file_details, get_search_results, find_gfilter, get_gfilters

import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.ERROR)

BUTTONS = {}

  
@Client.on_message((filters.group) & filters.text & filters.incoming) #group autofilter 
async def give_filter(client, message):
    if message.chat.type == enums.ChatType.PRIVATE:
        if message.from_user.id in ADMINS:
            return
    await auto_filter(client, message)


@Client.on_callback_query(filters.regex(r"^next"))
async def next_page(bot, query: CallbackQuery):
    ident, req, key, offset = query.data.split("_")
    if int(req) not in [query.from_user.id, 0]:
        return await query.answer("That's Not For You,\nRequest Your Own", show_alert=True)
    try:
        offset = int(offset)
    except:
        offset = 0
    search = BUTTONS.get(key)
    if not search:
        await query.answer("You are using one of my old messages, please send the request again.", show_alert=True)
        return

    files, n_offset, total = await get_search_results(search, offset=offset, filter=True)
    try:
        n_offset = int(n_offset)
    except:
        n_offset = 0

    if not files:
        return
    if SINGLE_BUTTON:
        btn = [
            [
                InlineKeyboardButton(
                    text=f"⚡ {get_size(file.file_size)} ◾ {file.file_name}", callback_data=f'file#{file.file_id}#{req}'
                ),
            ]
            for file in files
        ]
    else:
        btn = [
            [
                InlineKeyboardButton(
                    text=f"{file.file_name}",
                    callback_data=f'file#{file.file_id}',
                ),
                InlineKeyboardButton(
                    text=f"{get_size(file.file_size)}",
                    callback_data=f'file#{file.file_id}',
                ),
            ]
            for file in files
        ]
    if 0 < offset <= 10:
        off_set = 0
    elif offset == 0:
        off_set = None
    else:
        off_set = offset - 10
    if n_offset == 0:
        btn.append(
            [
                InlineKeyboardButton("⏪ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                InlineKeyboardButton(f"📃 ᴩᴀɢᴇꜱ: {math.ceil(int(offset) / 10) + 1} / {math.ceil(total / 10)}", callback_data="pages")
            ]
        )

    elif off_set is None:
        btn.append(
            [InlineKeyboardButton(f"🗓 {math.ceil(int(offset) / 10) + 1} / {math.ceil(total / 10)}", callback_data="pages"),
             InlineKeyboardButton("ɴᴇxᴛ ⏩", callback_data=f"next_{req}_{key}_{n_offset}")])
    else:
        btn.append(
            [
                InlineKeyboardButton("⏪ ʙᴀᴄᴋ", callback_data=f"next_{req}_{key}_{off_set}"),
                InlineKeyboardButton(f"🗓 {math.ceil(int(offset) / 10) + 1} / {math.ceil(total / 10)}", callback_data="pages"),
                InlineKeyboardButton("ɴᴇxᴛ ⏩", callback_data=f"next_{req}_{key}_{n_offset}")
            ],
        )
    try:
        await query.edit_message_reply_markup(
            reply_markup=InlineKeyboardMarkup(btn)
        )
    except MessageNotModified:
        pass
    await query.answer() 

@Client.on_callback_query()
async def cb_handler(client: Client, query: CallbackQuery):
    if query.data == "close_data":
        await query.message.delete()
    if query.data.startswith("file"):
        ident, file_id , req = query.data.split("#")
        if int(req) not in [query.from_user.id, 0]:
            return await query.answer("That's Not For You,\nRequest Your Own", show_alert=True)
        files_ = await get_file_details(file_id)
        if not files_:
            return await query.answer('No such file exist.', show_alert=True)
        await query.answer(url=f"https://t.me/{temp.U_NAME}?start={ident}_{file_id}")
    elif query.data.startswith("checksub"):
        if temp.AUTH_CHANNEL and not await is_requested(client, query):
            await query.answer("I Like Your Smartness, But  Be oversmart 😒", show_alert=True)
            return 
        ident, file_id = query.data.split("#")
        files_ = await get_file_details(file_id)
        if not files_:
            return await query.answer('No such file exist.')
        files = files_[0]
        title = files.file_name
        size = get_size(files.file_size)
        f_caption = files.caption
        if CUSTOM_FILE_CAPTION:
            try:
                f_caption = CUSTOM_FILE_CAPTION.format(file_name='' if title is None else title,
                                                       file_size='' if size is None else size,
                                                       file_caption='' if f_caption is None else f_caption)
            except Exception as e:
                logger.exception(e)
                f_caption = f_caption
        if f_caption is None:
            f_caption = f"{title}"
        await query.answer()
        await client.send_cached_media(
            chat_id=query.from_user.id,
            file_id=file_id,
            caption=f_caption,
            protect_content=True if ident == 'checksubp' else False
        )
      
async def auto_filter(client, msg, spoll=False):
    if spoll:
        message = msg.message.reply_to_message
        search, files, offset, total_results = spoll
    else:
        message = msg
        if spoll:
            return
        
        if message.text.startswith("/") or re.match(r"^[\U0001F600-\U000E007F]", message.text):
            return

        if len(message.text) >= 100:
            try:
                await message.delete()
            except:
                pass
            return

        search = re.sub(r'\n', ' ', message.text).lower()
        files, offset, total_results = await get_search_results(search, offset=0, filter=True)
        if not files:
            query = re.sub(
                r"\b(pl(i|e)*?(s|z+|ease|se|ese|(e+)s(e)?)|((send|snd|giv(e)?|gib)(\sme)?)|movie(s)?|new|latest|br((o|u)h?)*|^h(e|a)?(l)*(o)*|mal(ayalam)?|t(h)?amil|file|that|find|und(o)*|kit(t(i|y)?)?o(w)?|thar(u)?(o)*w?|kittum(o)*|aya(k)*(um(o)*)?|full\smovie|any(one)|with\ssubtitle(s)?)",
                "", search, flags=re.IGNORECASE) 
            files, offset, total_results = await get_search_results(query, offset=0, filter=True)
            if not files:
                google = search.replace(' ', "+")
                button = [
                [
                    InlineKeyboardButton("🍁 RΣASΩΠS", callback_data="nonmovie"),
                    InlineKeyboardButton("🔍 SΣARCH", url=f"https://google.com/search?q={google}")
                ]
                ]
                k = await msg.reply_text(text=f"Movie not found in Database", reply_markup=InlineKeyboardMarkup(button))                    
                await asyncio.sleep(45)
                try:
                    await message.delete()
                except:
                    pass
                return await k.delete()

    key = f"{message.chat.id}-{message.id}"
    req = message.from_user.id if message.from_user else 0
    if SINGLE_BUTTON:
        btn = [
            [
                InlineKeyboardButton(
                    text=f"⚡ {get_size(file.file_size)} ◾ {file.file_name}", callback_data=f'file#{file.file_id}#{req}'
                ),
            ]
            for file in files
        ]
    else:
        btn = [
            [
                InlineKeyboardButton(
                    text=f"{file.file_name}",
                    callback_data=f'file#{file.file_id}',
                ),
                InlineKeyboardButton(
                    text=f"{get_size(file.file_size)}",
                    callback_data=f'file#{file.file_id}',
                ),
            ]
            for file in files
        ]
    btn.insert(0, 
        [
        InlineKeyboardButton(f"🎬 {search} 🎬", callback_data="blahh")
        ]
              )
    if offset != "":
        BUTTONS[key] = search
        btn.append(
            [InlineKeyboardButton(text=f"🗓 1/{math.ceil(int(total_results) / 10)}", callback_data="pages"),
             InlineKeyboardButton(text="ɴᴇxᴛ ⏩", callback_data=f"next_{req}_{key}_{offset}")]
        )
    else:
        btn.append(
            [InlineKeyboardButton(text="🗓 1/1", callback_data="pages")]
        )

    cap = f"<b>Hey {message.from_user.mention}💝\n\n<i>📪 Your File is ready now</i></b>"
    result = await message.reply_text(cap, reply_markup=InlineKeyboardMarkup(btn))
    if spoll:
        await msg.message.delete()
