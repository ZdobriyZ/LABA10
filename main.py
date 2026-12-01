"""Command-line entry point for weather-cli."""

from __future__ import annotations

import argparse
import functools
import json
import logging
import sys
from pathlib import Path
from typing import Sequence

# Allows running "python main.py" directly from the project root.
SRC_DIR = Path(__file__).parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from weathercli import __version__, WeatherPipeline, WeatherReport
from weathercli.decorators import log_calls
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_rainfall_filter,
    create_pressure_normalizer,
)

PROJECT_DIR = Path(__file__).parent
LOG_PATH = PROJECT_DIR / "data" / "app.log"


def write_log(message: str, level: str = "INFO") -> None:
    """Append a timestamped message to data/app.log."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("weathercli")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.FileHandler(LOG_PATH, mode="a", encoding="utf-8")
        handler.setFormatter(
            logging.Formatter(
                "[%(asctime)s] [%(levelname)s] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )
        logger.addHandler(handler)

    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.log(log_level, message)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Create and parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Обработка числовых показаний метеостанции."
    )
    parser.add_argument(
        "-i", "--input", required=True,
        help="Путь к входному TXT-файлу (одно число на строку).",
    )
    parser.add_argument(
        "-o", "--output", default="data/output.txt",
        help="Путь к выходному TXT-файлу (по умолчанию data/output.txt).",
    )
    parser.add_argument(
        "-m", "--mode", choices=["process", "analyze", "stats"],
        default="process", help="Режим: обработка, анализ или статистика.",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Показывать подробности выполнения.",
    )
    parser.add_argument(
        "--celsius-to-fahrenheit", action="store_true",
        help="Перевести значения температуры из Цельсия в Фаренгейт.",
    )
    parser.add_argument(
        "--min-mm", type=float, default=None,
        help="Оставить значения осадков не меньше указанного числа (мм).",
    )
    parser.add_argument(
        "--reference", type=float, default=None,
        help="Вычесть указанное опорное значение давления.",
    )
    return parser.parse_args(argv)


def load_data(path: Path) -> tuple[list[float], int]:
    """Read one floating-point value per line from a TXT file."""
    try:
        if not path.exists():
            print(f"Ошибка: файл не найден: {path}")
            write_log(f"Файл не найден: {path}", "ERROR")
            return [], 1
        if not path.is_file():
            print(f"Ошибка: путь указывает не на файл: {path}")
            write_log(f"Путь не является файлом: {path}", "ERROR")
            return [], 1

        content = path.read_text(encoding="utf-8")
        if not content.strip():
            print("Предупреждение: входной файл пуст. Продолжаю с пустыми данными.")
            write_log(f"Входной файл пуст: {path}", "WARNING")
            return [], 0

        values: list[float] = []
        for line_number, line in enumerate(content.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                values.append(float(stripped))
            except ValueError as error:
                raise ValueError(
                    f"строка {line_number} не содержит число: {stripped!r}"
                ) from error

        write_log(f"Загружен файл: {path} ({len(content)} символов)")
        write_log(f"Загружено показаний: {len(values)}")
        return values, 0

    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла: {path}")
        write_log(f"Нет прав на чтение: {path}", "ERROR")
        return [], 1
    except (OSError, UnicodeError) as error:
        print(f"Ошибка чтения файла {path}: {error}")
        write_log(f"Ошибка чтения {path}: {error}", "ERROR")
        return [], 1
    except ValueError as error:
        print(f"Ошибка формата входного файла: {error}")
        write_log(f"Неверный формат данных: {error}", "ERROR")
        return [], 3


def save_data(path: Path, data: list[float]) -> int:
    """Save resulting values, creating missing parent directories."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        content = "".join(f"{value}\n" for value in data)
        path.write_text(content, encoding="utf-8")
        print(f"Результат сохранён: {path}")
        write_log(f"Результат сохранён: {path} ({len(data)} значений)")
        return 0
    except PermissionError:
        print(f"Ошибка: нет прав на запись в файл: {path}")
        write_log(f"Нет прав на запись: {path}", "ERROR")
        return 2
    except OSError as error:
        print(f"Ошибка записи файла {path}: {error}")
        write_log(f"Ошибка записи {path}: {error}", "ERROR")
        return 2


def selected_transformers(args: argparse.Namespace):
    """Build only the transformations selected by the user."""
    transformers = []
    if args.celsius_to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    if args.min_mm is not None:
        transformers.append(create_rainfall_filter(args.min_mm))
    if args.reference is not None:
        transformers.append(create_pressure_normalizer(args.reference))
    return transformers


def _run_pipeline(data: list[float], args: argparse.Namespace) -> list[float]:
    """Build and run the pipeline using the selected LR8 factories."""
    transformers = selected_transformers(args)
    if not transformers:
        print("Предупреждение: преобразования не заданы — данные не изменены.")
        write_log("Преобразования не заданы", "WARNING")
        return data

    logged_transformers = []
    for transformer in transformers:
        @functools.wraps(transformer)
        def logged_transformer(values, current=transformer):
            result = current(values)
            write_log(
                f"Применён преобразователь: {current.__name__}; "
                f"значений после операции: {len(result)}"
            )
            if args.verbose:
                print(
                    f"[VERBOSE] После {current.__name__}: "
                    f"{len(result)} значений"
                )
            return result

        logged_transformers.append(logged_transformer)

    pipeline = WeatherPipeline(logged_transformers)
    write_log(f"Запуск конвейера: {len(pipeline)} операций")
    result = pipeline.process(data)
    return result


def mode_process(data: list[float], args: argparse.Namespace) -> list[float]:
    """Run selected LR8 factories; verbose mode enables call logging."""
    if args.verbose:
        return log_calls(_run_pipeline)(data, args)
    return _run_pipeline(data, args)


def mode_analyze(data: list[float], args: argparse.Namespace) -> list[float]:
    """Apply selected transformations through the WeatherReport analyzer."""
    report = WeatherReport(data)
    transformers = selected_transformers(args)
    if not transformers:
        print("Предупреждение: преобразования не заданы — анализ без изменений.")
        write_log("Для analyze не заданы преобразования", "WARNING")
    for transformer in transformers:
        report(transformer)
        write_log(
            f"Применён фильтр/преобразователь: {transformer.__name__}; "
            f"значений осталось: {len(report)}"
        )
        if args.verbose:
            print(f"[VERBOSE] После {transformer.__name__}: {report.data}")
    print(report)
    print("Количество значений:", len(report))
    print("История операций:", report.history())
    return report.data


def mode_stats(data: list[float], args: argparse.Namespace) -> list[float]:
    """Print count, minimum, maximum, average, and unique-value count."""
    if not data:
        print("Статистика: данных нет.")
        write_log("Статистика рассчитана для пустого набора", "WARNING")
        return data

    print("Количество измерений:", len(data))
    print("Минимальное значение:", min(data))
    print("Максимальное значение:", max(data))
    print("Среднее значение:", sum(data) / len(data))
    print("Количество уникальных значений:", len(set(data)))
    if args.verbose:
        print("[VERBOSE] Все исходные значения:", data)
    write_log(f"Рассчитана статистика для {len(data)} значений")
    return data


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return the required process exit code."""
    args = parse_args(argv)
    write_log(f"Запуск weather-cli версии {__version__}")
    write_log(f"Аргументы: {vars(args)}")
    print(f"Weather CLI v{__version__}")

    input_path = Path(args.input)
    output_path = Path(args.output)

    data, exit_code = load_data(input_path)
    if exit_code != 0:
        return exit_code

    try:
        if args.mode == "process":
            result = mode_process(data, args)
            save_code = save_data(output_path, result)
            if save_code != 0:
                return save_code
        elif args.mode == "analyze":
            result = mode_analyze(data, args)
            save_code = save_data(output_path, result)
            if save_code != 0:
                return save_code
        elif args.mode == "stats":
            mode_stats(data, args)

        write_log("Работа программы завершена успешно")
        return 0
    except (ValueError, TypeError) as error:
        print(f"Ошибка обработки данных: {error}")
        write_log(f"Ошибка обработки: {error}", "ERROR")
        return 3


if __name__ == "__main__":
    sys.exit(main())
