import random

from .decorator import ensure
from .pieces import Pieces
from .player import Player

BOARD_SIZE = 10

# A cell is None if empty, or (piece, segment_index) if a boat is on it.
Cell = tuple[Pieces, int] | None


class BattleShip:
    """Battleship game between two players.

    Players are identified by their index: 0 for player_1, 1 for player_2.
    """
    @ensure("player_1", Player, "Need to be a Player")
    @ensure("player_2", Player, "Need to be a Player")
    def __init__(self, player_1: Player, player_2: Player) -> None:
        self._players = [player_1, player_2]

        self._turn = 0
        self._current_player = random.choice([0, 1])

        self._boards: list[list[list[Cell]]] = [
            [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
            for _ in range(2)
        ]
        self._pieces: list[list[Pieces]] = [[], []]
        # Cells shot BY each player.
        self._shots: dict[int, set[tuple[int, int]]] = {0: set(), 1: set()}

    # Get/Set
    @property
    def player_1(self) -> Player:
        return self._players[0]

    @player_1.setter
    @ensure("new_player", Player, "Need to be a Player")
    def player_1(self, new_player: Player) -> None:
        self._players[0] = new_player

    @property
    def player_2(self) -> Player:
        return self._players[1]

    @player_2.setter
    @ensure("new_player", Player, "Need to be a Player")
    def player_2(self, new_player: Player) -> None:
        self._players[1] = new_player

    @property
    def turn(self) -> int:
        return self._turn

    @property
    def current_player(self) -> int:
        return self._current_player

    # Helpers
    @staticmethod
    def _check_player(player: int) -> None:
        """Check that the player index is valid.

        Args:
            player (int): Index of the player.

        Raises:
            ValueError: If the index is not 0 or 1.
        """
        if player not in (0, 1):
            raise ValueError("Player must be 0 or 1")

    @staticmethod
    def _is_on_board(x: int, y: int) -> bool:
        """Check if a cell is inside the board.

        Args:
            x (int): Column of the cell.
            y (int): Row of the cell.

        Returns:
            bool: True if the cell is inside the board.
        """
        return 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE

    # Game logic
    @ensure("player", int, "Need to be an integer")
    @ensure("piece", Pieces, "Need to be a Pieces")
    @ensure("x", int, "Need to be an integer")
    @ensure("y", int, "Need to be an integer")
    @ensure("horizontal", bool, "Need to be a boolean")
    def place_piece(self, player: int, piece: Pieces, x: int, y: int,
                    horizontal: bool = True) -> None:
        """Place a boat on the board of a player, starting from (x, y) and
        going to the right (horizontal) or to the bottom (vertical).

        Args:
            player (int): Index of the player who owns the boat.
            piece (Pieces): Boat to place.
            x (int): Column of the first segment.
            y (int): Row of the first segment.
            horizontal (bool): Direction of the boat. Defaults to True.

        Raises:
            ValueError: If the game has already started, if the boat is already
                placed, goes outside of the board or overlaps another boat.
        """
        self._check_player(player)
        if self._turn > 0:
            raise ValueError("The game has already started")
        if any(piece is placed for placed in self._pieces[player]):
            raise ValueError("This boat is already placed")

        cells = [(x + i, y) if horizontal else (x, y + i) for i in range(piece.size)]

        for cell_x, cell_y in cells:
            if not self._is_on_board(cell_x, cell_y):
                raise ValueError("The boat goes outside of the board")
            if self._boards[player][cell_y][cell_x] is not None:
                raise ValueError("The boat overlaps another boat")

        for segment, (cell_x, cell_y) in enumerate(cells):
            self._boards[player][cell_y][cell_x] = (piece, segment)
        self._pieces[player].append(piece)

    @ensure("player", int, "Need to be an integer")
    @ensure("x", int, "Need to be an integer")
    @ensure("y", int, "Need to be an integer")
    def shoot(self, player: int, x: int, y: int) -> str:
        """Shoot on a cell of the enemy board.

        Args:
            player (int): Index of the player who shoots.
            x (int): Column of the target cell.
            y (int): Row of the target cell.

        Raises:
            ValueError: If the boats are not placed, the game is over, it is not
                the turn of the player, or the cell is invalid or already shot.

        Returns:
            str: "hit" if a boat is touched, "miss" otherwise.
        """
        self._check_player(player)
        if not all(self._pieces):
            raise ValueError("Boats are not placed yet")
        if self.is_terminated():
            raise ValueError("The game is over")
        if player != self._current_player:
            raise ValueError("It is not your turn")
        if not self._is_on_board(x, y):
            raise ValueError("The cell is outside of the board")
        if (x, y) in self._shots[player]:
            raise ValueError("This cell has already been shot")

        self._shots[player].add((x, y))
        target = self._boards[1 - player][y][x]
        if target is not None:
            piece, segment = target
            piece.hit(segment)
            result = "hit"
        else:
            result = "miss"

        self._current_player = 1 - player
        self._turn += 1
        return result

    def is_terminated(self) -> Player | bool:
        """Check if the game is finished or not.

        Returns:
            Player | bool: Return the player who lost the game or False.
        """
        for player, pieces in zip(self._players, self._pieces):
            if pieces and all(piece.is_sunk() for piece in pieces):
                return player
        return False

    @ensure("player", int, "Need to be an integer")
    def view_for(self, player: int) -> dict:
        """Build the state of the game as a given player is allowed to see it.
        Enemy boats are never revealed, only the shots on them.

        Args:
            player (int): Index of the player who looks at the game.

        Returns:
            dict: "my_board" and "enemy_board" (grids of "empty", "ship", "hit"
                or "miss") and "my_turn" (bool).
        """
        self._check_player(player)
        enemy = 1 - player

        def my_cell(x: int, y: int) -> str:
            has_boat = self._boards[player][y][x] is not None
            if (x, y) in self._shots[enemy]:
                return "hit" if has_boat else "miss"
            return "ship" if has_boat else "empty"

        def enemy_cell(x: int, y: int) -> str:
            if (x, y) in self._shots[player]:
                return "hit" if self._boards[enemy][y][x] is not None else "miss"
            return "empty"

        return {
            "my_board": [[my_cell(x, y) for x in range(BOARD_SIZE)]
                         for y in range(BOARD_SIZE)],
            "enemy_board": [[enemy_cell(x, y) for x in range(BOARD_SIZE)]
                            for y in range(BOARD_SIZE)],
            "my_turn": self._current_player == player,
        }
