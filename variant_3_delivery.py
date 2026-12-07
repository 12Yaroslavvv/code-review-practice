"""Модуль расчёта стоимости доставки по зонам, весу и срочности."""

from __future__ import annotations

# Тарифы доставки по зонам, руб./кг (источник: тарифная сетка логистики, 2026)
ZONE_RATES: dict[int, float] = {
    1: 120.0,  # Зона 1: доставка в пределах города
    2: 180.0,  # Зона 2: пригород до 50 км
    3: 260.0,  # Зона 3: область
    4: 390.0,  # Зона 4: межгород
}

# Названия тарифных зон для отчётов
ZONE_LABELS: dict[int, str] = {
    1: "город",
    2: "пригород",
    3: "область",
    4: "межгород",
}

# Параметры расчёта и ожидания (источник: регламент курьерской службы v2.1)
EXPRESS_RATE: float = 0.3  # Наценка 30% за срочную доставку
WAIT_SECONDS: int = 300  # Базовое время бесплатного ожидания курьера, сек
SECONDS_PER_MINUTE: int = 60  # Количество секунд в одной минуте
BYTES_IN_KILOBYTE: int = 1024  # Коэффициент пересчёта условного объёмного веса
GRAMS_IN_KILOGRAM: int = 1000  # Количество граммов в одном килограмме
ROUNDING_DECIMALS: int = 2  # Округление денежных сумм до копеек
MIN_ZONE: int = 1  # Минимальный номер зоны
MAX_ZONE: int = 4  # Максимальный номер зоны


def base_price(weight: float, rate: float) -> float:
    """Вычисляет базовую стоимость доставки по весу и тарифу зоны."""
    if weight <= 0 or rate < 0:
        return 0.0
    return weight * BYTES_IN_KILOBYTE / GRAMS_IN_KILOGRAM * rate


def express_surcharge(price: float, urgent: bool) -> float:
    """Добавляет наценку за срочность к базовой стоимости."""
    if price <= 0:
        return 0.0
    if urgent:
        return price + price * EXPRESS_RATE
    return price


def delivery(
    weight: float,
    zone: int,
    urgent: bool = False,
) -> tuple[float, str]:
    """Рассчитывает итоговую стоимость доставки с проверкой входных данных.

    Возвращает кортеж (итоговая_стоимость, статус_или_сообщение_об_ошибке).
    """
    if weight <= 0:
        return 0.0, "Ошибка: вес посылки должен быть больше 0 кг."

    rate = ZONE_RATES.get(zone)
    if rate is None:
        return (
            0.0,
            f"Ошибка: неизвестная зона {zone}. Допустимы зоны {MIN_ZONE}–{MAX_ZONE}.",
        )

    raw_price = base_price(weight, rate)
    final_price = express_surcharge(raw_price, urgent)
    return round(final_price, ROUNDING_DECIMALS), "OK"


def wait_for_courier() -> int:
    """Возвращает нормативное время ожидания курьера в секундах."""
    return WAIT_SECONDS


def batch_estimate(items: list[tuple[float, int, bool]]) -> list[float]:
    """Выполняет пакетный расчёт стоимости для списка посылок."""
    if not items:
        return []

    estimates: list[float] = []
    for item_weight, item_zone, is_urgent in items:
        price, status = delivery(item_weight, item_zone, is_urgent)
        if status == "OK":
            estimates.append(price)
    return estimates


def cheapest_zone(weight: float, urgent: bool = False) -> int | None:
    """Находит тарифную зону с минимальной стоимостью для заданного веса."""
    if weight <= 0:
        return None

    best_zone: int | None = None
    best_price: float | None = None
    for current_zone in ZONE_RATES:
        price, status = delivery(weight, current_zone, urgent)
        if status == "OK" and (best_price is None or price < best_price):
            best_price = price
            best_zone = current_zone
    return best_zone


def price_table(weight: float) -> dict[int, float]:
    """Строит таблицу обычной стоимости доставки по всем зонам."""
    if weight <= 0:
        return {}
    return {
        current_zone: delivery(weight, current_zone, False)[0]
        for current_zone in ZONE_RATES
    }


def estimate_route(legs: list[tuple[float, int, bool]]) -> float:
    """Суммирует стоимость доставки по всем отрезкам маршрута."""
    if not legs:
        return 0.0
    total_cost = 0.0
    for leg_weight, leg_zone, is_urgent in legs:
        price, status = delivery(leg_weight, leg_zone, is_urgent)
        if status == "OK":
            total_cost += price
    return round(total_cost, ROUNDING_DECIMALS)


def sum_estimates(estimates: list[float]) -> float:
    """Вычисляет общую сумму по списку рассчитанных стоимостей."""
    if not estimates:
        return 0.0
    return round(sum(estimates), ROUNDING_DECIMALS)


def zone_label(zone: int) -> str:
    """Возвращает текстовое название зоны по её номеру."""
    return ZONE_LABELS.get(zone, "неизвестно")


def batch_with_labels(
    items: list[tuple[float, int, bool]],
) -> list[tuple[str, float]]:
    """Возвращает список пар (название_зоны, стоимость) для пакета посылок."""
    if not items:
        return []
    labeled_results: list[tuple[str, float]] = []
    for item_weight, item_zone, is_urgent in items:
        price, status = delivery(item_weight, item_zone, is_urgent)
        if status == "OK":
            labeled_results.append((zone_label(item_zone), price))
    return labeled_results


def wait_minutes() -> int:
    """Возвращает нормативное время ожидания курьера в минутах."""
    return WAIT_SECONDS // SECONDS_PER_MINUTE


def main() -> None:
    """Запускает демонстрационный расчёт стоимости доставки."""
    sample_parcels = [(2.5, 1, False), (5.0, 2, True), (1.2, 4, False)]
    estimates = batch_estimate(sample_parcels)
    total_sum = sum_estimates(estimates)
    optimal_zone = cheapest_zone(3.0, urgent=False)

    print("Расчёты по посылкам:", estimates)
    print("Итоговая сумма, руб.:", total_sum)
    if optimal_zone is not None:
        print(
            f"Самая выгодная зона для 3 кг: {optimal_zone} "
            f"({zone_label(optimal_zone)})",
        )
    print(f"Время бесплатного ожидания: {wait_minutes()} мин.")


if __name__ == "__main__":
    main()
