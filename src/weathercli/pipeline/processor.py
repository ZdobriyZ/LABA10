"""Class that applies a sequence of weather transformations."""

from collections.abc import Callable, Iterator


class WeatherPipeline:
    """Run transformations in order and expose them for iteration."""

    def __init__(
        self,
        transformers: list[Callable[[list[float]], list[float]]],
    ) -> None:
        self._transformers = list(transformers)

    def process(self, data: list[float]) -> list[float]:
        """Apply all transformations and return the final list."""
        current = data

        for transformer in self._transformers:
            current = transformer(current)
            print(f"[PIPELINE] {transformer.__name__}")
            print(f"Промежуточный результат: {current}")

        return current

    def __len__(self) -> int:
        """Return the number of transformations in the pipeline."""
        return len(self._transformers)

    def __iter__(self) -> Iterator[Callable[[list[float]], list[float]]]:
        """Iterate over transformations."""
        return iter(self._transformers)
