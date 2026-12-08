import uvicorn
import socketio


sio = socketio.AsyncServer(
    async_mode="asgi", cors_allowed_origins=["http://localhost:8084"]
)
app = socketio.ASGIApp(sio)

players = {}
battleShip = None


async def get_opponent_board(sid) -> list:
    if battleShip.player_1 == sid:
        return battleShip.board_player_2
    else:
        return battleShip.board_player_1


async def check_board(data:dict, board) -> bool:
    x,y = data.get(x), data.get(y)
    if isinstance(board[x][y], bool):
         if board[x][y] == True:
             pass


@sio.event
async def start_game(sid):
     global battleShip
     if len(players) != 2:
          raise Exception("We need to be 2 to play !")
     else:
        players = []
        for id, auth in players.items():
             players.append(id)
        battleShip = BattleShip(player_1=players[0],player_2=players[1])


@sio.event
async def connect(sid, environ, auth): 
    players[sid] = auth 
    print(f"User {auth} connected with id {sid}.")


@sio.event
async def disconnect(sid) :
    del players[sid]
    print(f"User with id {sid} disconnected.")

players = {}
board_player1 = []
board_player2 = []

async def get_opponent_board(sid) -> list:
    for sid,board in players.items():
            if sid != sid:
                 return board

async def check_board(data:dict, board) -> bool:
    x,y = data.get(x), data.get(y)
    if isinstance(board[x][y], bool):
         


    
@sio.event
async def connect(sid, environ, auth) : 
    players[sid] = [] #future board
    print(f"User {auth} connected with id {sid}.")

@sio.event
async def disconnect(sid) :
    del players[sid]
    print(f"User with id {sid} disconnected.")

@sio.on("send_attack")
async def send_attack(sid, data:dict):
    """ Function called by the web client sending x,y coordinate (in dict) of their attack on the opponent board"""
    board = await get_opponent_board(sid)
    hit = check_board(data, board)
    await sio.emit(event="result_attack", data=hit, to=sid)


def main():
    uvicorn.run("server.server:app", host="127.0.0.1", port=8000)
