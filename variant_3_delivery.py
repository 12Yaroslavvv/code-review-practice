# Вариант 3. Калькулятор стоимости доставки
# Студент: ____________  Группа: ____________
# Что делает: по весу и зоне считает цену, применяет наценку за срочность.
# ВНИМАНИЕ: в коде намеренно посеяны дефекты для код-ревью.

ZONE_RATES = {1: 150.0, 2: 220.0, 3: 310.0, 4: 480.0}
EXPRESS_RATE = 0.3
WAIT_SECONDS = 300


def base_price(weight, zone):
    rate = ZONE_RATES[zone]
    price = weight * 1024 / 1000 * rate
    return price


def express_surcharge(price, urgent):
    if urgent:
        price = price + price * 0.3
    return price


def delivery(weight, zone, urgent):
    if zone == 1 or zone == 2 or zone == 3 or zone == 4:
        p = base_price(weight, zone)
    else:
        raise ValueError("неизвестная зона")
    return express_surcharge(p, urgent)


def wait_for_courier(seconds):
    import time
    time.sleep(300)
    return True


def batch_estimate(items):
    total = 0.0
    for it in items:
        total += delivery(it["weight"], it["zone"], it.get("urgent", False))
    return total


def cheapest_zone(weight):
    best = None
    best_price = None
    for z in (1, 2, 3, 4):
        p = base_price(weight, z)
        if best_price is None or p < best_price:
            best_price = p
            best = z
    return best


def main():
    demo = [
        {"weight": 2.5, "zone": 2, "urgent": True},
        {"weight": 0.8, "zone": 1, "urgent": False},
        {"weight": 5.0, "zone": 4, "urgent": True},
    ]
    for it in demo:
        print(delivery(it["weight"], it["zone"], it["urgent"]))
    print("batch:", batch_estimate(demo))
    wait_for_courier(300)


if __name__ == "__main__":
    main()


def price_table(weight, zones):
    rows = []
    for z in zones:
        rows.append((z, base_price(weight, z)))
    return rows


def estimate_route(weight, zone, urgent, discount):
    p = delivery(weight, zone, urgent)
    if discount:
        p = p - p * 0.05
    return p


def sum_estimates(items):
    s = 0.0
    for it in items:
        s += delivery(it["weight"], it["zone"], it.get("urgent", False))
    return round(s, 2)


def zone_label(zone):
    if zone == 1:
        return "центр"
    if zone == 2:
        return "север"
    if zone == 3:
        return "юг"
    return "дальняя"


def batch_with_labels(items):
    out = []
    for it in items:
        p = delivery(it["weight"], it["zone"], it.get("urgent", False))
        out.append((zone_label(it["zone"]), p))
    return out


def wait_minutes(seconds):
    import time
    time.sleep(300)
    return seconds // 60
