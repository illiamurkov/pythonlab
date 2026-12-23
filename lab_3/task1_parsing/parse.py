#.\lab_3\task1_parsing\.venv\Scripts\python.exe .\lab_3\task1_parsing\parse.py
import json
import re
from collections import Counter
from pathlib import Path
from bs4 import BeautifulSoup
import requests


URL = "https://hcdinamo.by/"


def clean_text(text: str) -> str:
    return " ".join(text.split())


def extract_price_number(price_str: str) -> float | None:
    if not price_str:
        return None
    normalized = price_str.replace(",", ".").replace("\xa0", " ")
    match = re.search(r"(\d+(?:\.\d+)?)", normalized)
    return float(match.group(1)) if match else None


def parse_matches(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    events: list[dict] = []

    # Ищем блоки матчей/событий и извлекаем поля с безопасными проверками
    for card in soup.select("a, div, li"):
        text = clean_text(card.get_text(" ", strip=True))
        # Отбираем только компактные карточки с датой и временем формата "19 декабря, 2026 17:00"
        date_match = re.search(
            r"(\d{1,2}\s+[а-яА-ЯёЁ]+\s*,?\s*\d{4})\s+(\d{1,2}:\d{2})", text
        )
        if not date_match:
            continue
        if len(text) > 350 or "Динамо-Минск" not in text:
            continue

        date_str, time_str = date_match.group(1), date_match.group(2)

        # Пытаемся найти название площадки (например, "Минск-Арена" или "... Арена")
        venue_match = re.search(r"([А-ЯЁA-Za-z0-9«»\-\s]*Арена[А-ЯЁA-Za-z0-9«»\-\s]*)", text)
        venue = clean_text(venue_match.group(1)) if venue_match else "Не указано"

        # Ищем упоминание цены (если есть на странице)
        price_match = re.search(r"(\d+[\s\d]*(?:[.,]\d+)?\s*(?:BYN|руб\.?|₽))", text, re.IGNORECASE)
        price_raw = clean_text(price_match.group(1)) if price_match else None
        price_val = extract_price_number(price_raw) if price_raw else None

        # Ищем возрастное ограничение (например, 0+, 6+, 12+, 16+, 18+)
        age_match = re.search(r"\b(0\+|6\+|12\+|16\+|18\+)\b", text)
        age_limit = age_match.group(1) if age_match else "Не указано"

        # Формируем название события вокруг "Динамо-Минск"
        teams_match = re.search(r"([А-ЯЁA-Za-z\-]+(?:\s+[А-ЯЁA-Za-z\-]+)?\s+\d+:\d+\s+[А-ЯЁA-Za-z\-]+(?:\s+[А-ЯЁA-Za-z\-]+)?)", text)
        if teams_match:
            title = clean_text(teams_match.group(1))
        else:
            title = f"Матч с участием ХК Динамо-Минск ({date_str})"

        event = {
            "title": title,
            "datetime": f"{date_str} {time_str}",
            "venue": venue,
            "price_raw": price_raw if price_raw else "Не указано",
            "price_value": price_val,
            "age_limit": age_limit,
        }
        events.append(event)

    # Убираем дубликаты по связке названия и даты/времени
    unique_events: list[dict] = []
    seen = set()
    for ev in events:
        key = (ev["title"], ev["datetime"], ev["venue"])
        if key not in seen:
            seen.add(key)
            unique_events.append(ev)

    return unique_events


def analyze_events(events: list[dict]) -> dict:
    # Самая загруженная площадка
    venues = [e["venue"] for e in events if e["venue"] != "Не указано"]
    venue_counts = Counter(venues)
    busiest_venue = venue_counts.most_common(1)[0] if venue_counts else ("Не определено", 0)

    # Статистика по ценам (если цены найдены)
    priced_events = [e for e in events if e["price_value"] is not None]
    if priced_events:
        prices = [e["price_value"] for e in priced_events]
        min_price = min(prices)
        max_price = max(prices)
        avg_price = round(sum(prices) / len(prices), 2)
        cheapest_event = min(priced_events, key=lambda x: x["price_value"])
        most_expensive_event = max(priced_events, key=lambda x: x["price_value"])
    else:
        min_price = None
        max_price = None
        avg_price = None
        cheapest_event = None
        most_expensive_event = None

    return {
        "total_events": len(events),
        "busiest_venue": {"name": busiest_venue[0], "events_count": busiest_venue[1]},
        "min_price": min_price,
        "max_price": max_price,
        "avg_price": avg_price,
        "cheapest_event": cheapest_event,
        "most_expensive_event": most_expensive_event,
    }


def main() -> None:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(URL, headers=headers, timeout=15)
    response.raise_for_status()
    response.encoding = response.apparent_encoding or "utf-8"

    events = parse_matches(response.text)
    stats = analyze_events(events)

    output_data = {
        "source": URL,
        "statistics": stats,
        "events": events,
    }

    out_path = Path(__file__).with_name("events_report.json")
    out_path.write_text(json.dumps(output_data, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Найдено событий: {stats['total_events']}")
    print(
        f"Самая загруженная площадка: {stats['busiest_venue']['name']} "
        f"({stats['busiest_venue']['events_count']} событий)"
    )
    if stats["min_price"] is not None:
        print(f"Мин. цена: {stats['min_price']}, Макс. цена: {stats['max_price']}, Средняя: {stats['avg_price']}")
        print(f"Самый дешевый билет: {stats['cheapest_event']['title']} ({stats['cheapest_event']['price_raw']})")
        print(f"Самый дорогой билет: {stats['most_expensive_event']['title']} ({stats['most_expensive_event']['price_raw']})")
    else:
        print("Цены билетов на главной странице не указаны — сохранены все найденные события и площадки.")
    print(f"Отчёт сохранён в файл: {out_path.name}")


if __name__ == "__main__":
    main()