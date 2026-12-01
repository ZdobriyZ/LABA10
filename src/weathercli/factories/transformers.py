"""Closures that transform lists of weather measurements."""

from collections.abc import Callable


def create_celsius_to_fahrenheit() -> Callable[[list[float]], list[float]]:
    """Return a transformer converting Celsius values to Fahrenheit."""
    def transformer(data: list[float]) -> list[float]:
        return [value * 9 / 5 + 32 for value in data]

    return transformer


def create_rainfall_filter(
    min_mm: float,
) -> Callable[[list[float]], list[float]]:
    """Return a filter keeping rainfall values greater than or equal to min_mm."""
    def transformer(data: list[float]) -> list[float]:
        return [value for value in data if value >= min_mm]

    return transformer


def create_pressure_normalizer(
    reference: float,
) -> Callable[[list[float]], list[float]]:
    """Return a transformer subtracting the reference pressure from each value."""
    def transformer(data: list[float]) -> list[float]:
        return [value - reference for value in data]

    return transformer


def create_pipeline(
    transformers: list[Callable[[list[float]], list[float]]],
) -> Callable[[list[float]], list[float]]:
    """Return a function applying transformers in their listed order."""
    def pipeline(data: list[float]) -> list[float]:
        result = data

        for transformer in transformers:
            result = transformer(result)

        return result

    return pipeline
