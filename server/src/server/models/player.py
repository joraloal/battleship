from .decorator import ensure

class Player:
    """General informations about the player
    """

    def __init__(self, name:str) -> None:
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    @ensure("valeur", str, "Need to be a string")
    def name(self, valeur: str) -> None:
        self._name = valeur
