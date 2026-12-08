import random
from pathlib import Path

import socketio
import uvicorn

from .models import BOARD_SIZE, BattleShip, Pieces, Player

CLIENT_DIR = Path(__file__).resolve().parents[3] / "client"

# Fleet of each player: ship_id -> (name, size). The size is never sent by the client.
FLEET = {
    "carrier": ("Carrier", 5),
    "battleship": ("Battleship", 4),
    "cruiser": ("Cruiser", 3),
    "submarine": ("Submarine", 3),
    "destroyer": ("Destroyer", 2),
}

sio = socketio.AsyncServer(async_mode="asgi", cors_allowed_origins="*")
app = socketio.ASGIApp(sio, static_files={
    "/": str(CLIENT_DIR / "index.html"),
    "/script.js": str(CLIENT_DIR / "script.js"),
    "/style.css": str(CLIENT_DIR / "style.css"),
})

slots: list[str | None] = [None, None]       # sid of player 0 and player 1
placed: list[set[str]] = [set(), set()]      # ship ids already placed by each player
game: BattleShip | None = None


def is_battle_phase() -> bool:
    """Check if both players have placed their whole fleet.

    Returns:
        bool: True if the battle can start.
    """
    return all(len(ships) == len(FLEET) for ships in placed)


async def send_state(message: str | None = None) -> None:
    """Send to each player the state of the game as he is allowed to see it.

    Args:
        message (str | None): Message shown to both players. Defaults to None.
    """
    if game is None:
        return
    loser = game.is_terminated()
    for player, sid in enumerate(slots):
        if sid is None:
            continue
        view = game.view_for(player)
        view["phase"] = "over" if loser else ("battle" if is_battle_phase() else "placement")
        view["remaining_ships"] = [
            {"id": ship_id, "name": name, "size": size}
            for ship_id, (name, size) in FLEET.items() if ship_id not in placed[player]
        ]
        view["you_lost"] = bool(loser) and loser is (game.player_1 if player == 0 else game.player_2)
        view["message"] = message
        await sio.emit("state", view, to=sid)


async def send_error(sid: str, message: str) -> None:
    await sio.emit("error_msg", message, to=sid)


def place_randomly(player: int) -> None:
    """Place every remaining boat of a player at a random valid position.

    Args:
        player (int): Index of the player.
    """
    for ship_id, (name, size) in FLEET.items():
        if ship_id in placed[player]:
            continue
        while True:
            horizontal = random.choice([True, False])
            x = random.randrange(BOARD_SIZE)
            y = random.randrange(BOARD_SIZE)
            try:
                game.place_piece(player, Pieces(name, size), x, y, horizontal)
            except ValueError:
                continue
            placed[player].add(ship_id)
            break


@sio.event
async def connect(sid, environ, auth=None):
    global game, placed
    if None not in slots:
        raise socketio.exceptions.ConnectionRefusedError("The game is full")
    slots[slots.index(None)] = sid
    print(f"Player connected: {sid}")

    if None in slots:
        await sio.emit("waiting", to=sid)
        return

    placed = [set(), set()]
    game = BattleShip(Player("Player 1"), Player("Player 2"))
    await send_state("Place your boats!")


@sio.event
async def disconnect(sid, reason=None):
    global game
    if sid in slots:
        slots[slots.index(sid)] = None
    game = None
    print(f"Player disconnected: {sid}")
    for other in slots:
        if other:
            await sio.emit("opponent_left", to=other)


@sio.event
async def place_ship(sid, data):
    """Data: {"ship_id": str, "x": int, "y": int, "horizontal": bool}."""
    if game is None or sid not in slots:
        return
    player = slots.index(sid)
    try:
        ship_id = data["ship_id"]
        if ship_id not in FLEET:
            raise ValueError("Unknown ship")
        if ship_id in placed[player]:
            raise ValueError("This ship is already placed")
        name, size = FLEET[ship_id]
        game.place_piece(player, Pieces(name, size), int(data["x"]), int(data["y"]),
                         bool(data["horizontal"]))
    except (ValueError, KeyError, TypeError) as error:
        await send_error(sid, str(error))
        return
    placed[player].add(ship_id)
    await send_state("Battle starts!" if is_battle_phase() else None)


@sio.event
async def random_placement(sid, data=None):
    if game is None or sid not in slots:
        return
    place_randomly(slots.index(sid))
    await send_state("Battle starts!" if is_battle_phase() else None)


@sio.event
async def shoot(sid, data):
    """Data: {"x": int, "y": int}."""
    if game is None or sid not in slots:
        return
    if not is_battle_phase():
        await send_error(sid, "Wait until both fleets are placed")
        return
    try:
        result = game.shoot(slots.index(sid), int(data["x"]), int(data["y"]))
    except (ValueError, KeyError, TypeError) as error:
        await send_error(sid, str(error))
        return
    await send_state("Hit!" if result == "hit" else "Miss!")


def main():
    uvicorn.run("server.server:app", host="0.0.0.0", port=8000)
