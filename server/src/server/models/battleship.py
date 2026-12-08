import random

from .pieces import Pieces
from .player import Player
from .decorateur import ensure

class BattleShip:
    """Board of the battleship game.
    """
    def __init__(self, player_1:Player, player_2:Player) -> None:
        self._player_1 = player_1
        self._player_2 = player_2

        self.turn = 0
        self.player_turn = random.choice([0, 1])

        self._board_player_1 = [[False for _ in range(10)] for _ in range(10)]
        self._pieces_player_1 = []
        self._board_player_2 = [[False for _ in range(10)] for _ in range(10)]
        self._pieces_player_2 = []

    # Get/Set
    @property
    def player_1(self) -> Player:
        return self._player_1

    @player_1.setter
    @ensure("new_name", Player, "Need to be a string")
    def player_1(self, new_name: Player) -> None:
        self._player_1 = new_name

    @property
    def player_2(self) -> Player:
        return self._player_2

    @player_2.setter
    @ensure("new_name", Player, "Need to be a string")
    def player_2(self, new_name: Player) -> None:
        self._player_2 = new_name

    @property
    def board_player_1(self) -> list[list[Pieces|bool]]:
        new_list = list()
        for elem in self._board_player_1:
            new_list.append(list(elem))
        return new_list

    @board_player_1.setter
    @ensure("new_list", list, "Need to be a list of list")
    def board_player_1(self, new_list: list[list[Pieces|bool]]) -> None:
        self._board_player_1 = new_list

    @property
    def board_player_2(self) -> list[list[Pieces|bool]]:
        new_list = list()
        for elem in self._board_player_2:
            new_list.append(list(elem))
        return new_list

    @board_player_2.setter
    @ensure("new_list", list, "Need to be a list of list")
    def board_player_2(self, new_list: list[list[Pieces|bool]]) -> None:
        self._board_player_2 = new_list

    @ensure("player", Player, "Need to be a Player")
    def make_turn(self, player:Player):
        """Main action to do for the player.

        Args:
            player (Player): _description_
        """
        pass

    @ensure("list_pieces", list, "Need to be a list of Pieces")
    def put_pieces_on_board(self, list_pieces:list[Pieces]):
        """Put different ships on the board. Keep warning to limit of the board.
        Update self._pieces_player_{1, 2} with these pieces to make a check if
        the game is terminated or not.

        Args:
            list_pieces (list[Pieces]): List that need to be place
        """
        pass

    def is_terminated(self) -> Player | bool:
        """Check if the game is finished or not.

        Returns:
            Player | bool: Return the player who lost the game or False.
        """
        flag = True
        for piece in self._pieces_player_1:
            if not piece.is_dead():
                flag = False

        if not flag:
            return self.player_1

        for piece in self._pieces_player_2:
            if not piece.is_dead():
                flag = False

        if not flag:
            return self.player_2

        return False
