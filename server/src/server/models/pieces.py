from .decorateur import ensure

class Pieces:
    """Boat pieces with their size.
    """
    def __init__(self, name:str, size:int) -> None:
        self._name = name
        self._touched = [False for _ in range(size)]

    # Get/Set
    @property
    def name(self) -> str:
        return self._name

    @name.setter
    @ensure("new_name", str, "Need to be a string")
    def name(self, new_name: str) -> None:
        self._name = new_name

    @property
    def touched(self) -> list:
        return list(self._touched)

    @touched.setter
    @ensure("new_touched", list, "Need to be a list")
    def touched(self, new_touched: list) -> None:
        self._touched = new_touched

    def is_dead(self) -> bool:
        """Check if the boat is completly touched or not.

        Returns:
            bool: True if no more touch needed.
        """
        return all(self.touched)

    def set_touched(self, index:int) -> None:
        """Set the list touched to update the boat
        """
        if 0 <= index <= len(self._touched):
            self._touched[index] = True
        else:
            raise IndexError("Index out of bounds")
