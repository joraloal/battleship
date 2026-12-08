from .decorator import ensure

class Player:
    """General information about the player.
    """
    @ensure("name", str, "Need to be a string")
    def __init__(self, name: str) -> None:
        self._name = name

    # Get/Set
    @property
    def name(self) -> str:
        return self._name

    @name.setter
    @ensure("new_name", str, "Need to be a string")
    def name(self, new_name: str) -> None:
        self._name = new_name
