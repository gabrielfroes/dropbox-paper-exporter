import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DROPBOX_TOKEN = os.getenv('DROPBOX_TOKEN')
EXPORT_DIR = os.getenv('EXPORT_DIR', './exported_docs')

if not DROPBOX_TOKEN:
    raise ValueError("Error: DROPBOX_TOKEN not found in .env file.")