import re
from os import environ
from aiohttp import web

id_pattern = re.compile(r'^.\d+$')
def is_enabled(value, default):
    if value.lower() in ["true", "yes", "1", "enable", "y"]:
        return True
    elif value.lower() in ["false", "no", "0", "disable", "n"]:
        return False
    else:
        return default
    
# Bot information
SESSION = "CrossBot"
API_ID = int(21106348)
API_HASH = "b780abd71bf04ae509b6edf9a081c9d3"
BOT_TOKEN = "8038413902:AAG_QT_7YK--Fm6ZMyTzGL2--wAPCtK7QEw"

# Bot settings
CACHE_TIME = int(environ.get('CACHE_TIME', 300))
USE_CAPTION_FILTER = bool(environ.get('USE_CAPTION_FILTER', False))
PICS = ["https://graph.org/file/c32f5b2fbbadc4c78d767.jpg", "https://graph.org/file/124039c5f8c961cb33405.jpg", "https://graph.org/file/264c15a1409f7324d1c27.jpg", "https://graph.org/file/236abf242c369e081efb9.jpg"]       

# Admins, Channels & Users
ADMINS = [int(admin) if id_pattern.search(admin) else admin for admin in '1944809826 6123610560'.split()]
CHANNELS = [int(ch) if id_pattern.search(ch) else ch for ch in '-1002350541378 -1001910344348 -1001960087138'.split()]
auth_users = [int(user) if id_pattern.search(user) else user for user in ''.split()]
AUTH_USERS = (auth_users + ADMINS) if auth_users else []
auth_grp = environ.get('AUTH_GROUP')
AUTH_GROUPS = [int(ch) for ch in auth_grp.split()] if auth_grp else None

# MongoDB information
DATABASE_URI = "mongodb+srv://mijeceg970:ySMVFyFmTaisi0na@cluster0.jd62h.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
REQ_DB = "mongodb+srv://mijeceg970:ySMVFyFmTaisi0na@cluster0.jd62h.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"
DATABASE_NAME = "Cluster0"
COLLECTION_NAME = 'TG_Files'
SINGLE_BUTTON = True
# Others
LOG_CHANNEL = int(-1002429577130)
CUSTOM_FILE_CAPTION = "<code>{file_name}</code>\n\n🔗 𝗠𝗢𝗩𝗜𝗘𝗦 𝗨𝗣𝗗𝗔𝗧𝗘𝗦 ☞\nhttps://t.me/+ujMUGaw35J9lODlh\nhttps://t.me/+ujMUGaw35J9lODlh\n\n🔗 𝗠𝗔𝗜𝗡 𝗚𝗥𝗢𝗨𝗣 ☞\nhttps://t.me/+DsxrD35B5BBiNzVl\nhttps://t.me/+DsxrD35B5BBiNzVl"

INDEX_REQ_CHANNEL = int(environ.get('INDEX_REQ_CHANNEL', LOG_CHANNEL))
FILE_STORE_CHANNEL = [int(ch) for ch in (environ.get('FILE_STORE_CHANNEL', '')).split()]
PROTECT_CONTENT = is_enabled((environ.get('PROTECT_CONTENT', "False")), False)
PUBLIC_FILE_STORE = is_enabled((environ.get('PUBLIC_FILE_STORE', "True")), True)
