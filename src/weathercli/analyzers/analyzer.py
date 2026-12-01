"""Class for applying transformations and keeping their history."""

from collections.abc import Callable


class WeatherReport:
    """Store weather values and record applied transformations."""

    def __init__(self, data: list[float]) -> None:
        self._data = data
        self._history: list[str] = []

    def __call__(
        self,
        transformer: Callable[[list[float]], list[float]],
    ) -> "WeatherReport":
        """Apply a transformer and save its name in the history."""
        self._data = transformer(self._data)
        self._history.append(transformer.__name__)
        return self

    def __len__(self) -> int:
        """Return the number of stored measurements."""
        return len(self._data)

    def __str__(self) -> str:
        """Return a short readable representation of the report."""
        return f"Погодный отчёт: {self._data[:5]}"

    def history(self) -> list[str]:
        """Return a copy of the transformation history."""
        return self._history.copy()

    @property
    def data(self) -> list[float]:
        """Return a copy of the current measurements."""
        return self._data.copy()
