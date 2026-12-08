from .decorator import ensure


class Pieces:
    """Boat with its name and the state of each of its segments.
    """
    @ensure("name", str, "Need to be a string")
    @ensure("size", int, "Need to be an integer")
    def __init__(self, name: str, size: int) -> None:
        if size <= 0:
            raise ValueError("Size must be positive")
        self._name = name
        self._hits = [False] * size

    # Get/Set
    @property
    def name(self) -> str:
        return self._name

    @name.setter
    @ensure("new_name", str, "Need to be a string")
    def name(self, new_name: str) -> None:
        self._name = new_name

    @property
    def size(self) -> int:
        return len(self._hits)

    @property
    def hits(self) -> list[bool]:
        return list(self._hits)

    # Game logic
    @ensure("index", int, "Need to be an integer")
    def hit(self, index: int) -> None:
        """Mark one segment of the boat as hit.

        Args:
            index (int): Index of the segment, from 0 to size - 1.

        Raises:
            IndexError: If the index is outside of the boat.
        """
        if not 0 <= index < self.size:
            raise IndexError(f"Index {index} out of range for a boat of size {self.size}")
        self._hits[index] = True

    def is_sunk(self) -> bool:
        """Check if every segment of the boat has been hit.

        Returns:
            bool: True if the boat is sunk.
        """
        return all(self._hits)
