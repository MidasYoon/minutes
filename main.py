import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI

from routes.meeting_route import meeting_router

load_dotenv()

app = FastAPI()
app.include_router(meeting_router, prefix="/meeting")

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
