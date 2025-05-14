from pyrogram import Client, filters
from pyrogram.types import ChatJoinRequest
from ... import ADMINS
from ...database import req_db
from ...utils import temp
        
@Client.on_chat_join_request()
async def join_reqs(_, join_req: ChatJoinRequest):
    user_id = join_req.from_user.id
    if join_req.chat.id != temp.AUTH_CHANNEL:
        return
    try:
        await req_db.add_req(user_id)
    except Exception as e:
        print(f"Error while adding join request: {e}")
