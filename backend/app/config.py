import os

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "")
MONGODB_DB = os.getenv("MONGODB_DB", "insightflow")

# Vercel serverless caps request bodies around 4.5 MB, so we cap uploads below that.
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(4 * 1024 * 1024)))

# Cap rows we keep per dataset (keeps the Mongo document under the 16 MB limit and
# keeps analysis fast). Uploads larger than this are truncated with a flag.
MAX_ROWS = int(os.getenv("MAX_ROWS", "5000"))
