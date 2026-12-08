import uvicorn
import socketio

sio = socketio.AsyncServer(
    async_mode="asgi", cors_allowed_origins=["http://localhost:8084"]
)
app = socketio.ASGIApp(sio)


def main():
    uvicorn.run("server.server:app", host="127.0.0.1", port=8000)
