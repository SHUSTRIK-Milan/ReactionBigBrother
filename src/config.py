from os import getenv
from dotenv import load_dotenv

load_dotenv()


TOKEN = getenv("BOT_TOKEN")
WEBHOOK_URL = getenv("WEBHOOK_URL")
PORT = getenv("PORT")
