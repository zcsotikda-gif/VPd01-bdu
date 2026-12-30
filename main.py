"""Мини-CLI: GET по адресу, страна, случайная собака.

Запуск: python main.py
"""

import os

from dotenv import load_dotenv

from http_client import ApiError, get

load_dotenv()

COUNTRIES_URL = "https://api.restcountries.com/countries/v5/name"


def country_info(name: str) -> dict:
    """Три ключевых поля страны: название, столица, население.

    Реальный ответ v5 (проверено 30.12.2026): {"data": {"objects": [...], "meta": {...}}}.
    Название — names.common, столицы — список capitals из объектов {"name": ..., ...}.
    """
    key = os.getenv("RESTCOUNTRIES_KEY", "").strip()
    if not key:
        raise ApiError(
            "Нужен ключ restcountries: зарегистрируйтесь на restcountries.com "
            "и впишите его в .env (RESTCOUNTRIES_KEY)."
        )
    data = get(COUNTRIES_URL, params={"q": name}, headers={"Authorization": f"Bearer {key}"})
    objects = data.get("data", {}).get("objects") if isinstance(data, dict) else None
    if not objects:
        raise ApiError(f"Страна «{name}» не найдена.")
    country = objects[0]
    if len(objects) > 1:
        others = ", ".join(o.get("names", {}).get("common", "?") for o in objects[1:5])
        print(f"Нашлось несколько совпадений, беру первое. Ещё есть: {others}")
    capital = country.get("capitals") or [{}]
    capital = capital[0].get("name") if isinstance(capital[0], dict) else capital[0]
    return {
        "name": country.get("names", {}).get("common", name),
        "capital": capital or "—",
        "population": country.get("population"),
    }


def random_dog() -> str:
    """Ссылка на случайную фотографию собаки."""
    return get("https://dog.ceo/api/breeds/image/random")["message"]


def main() -> None:
    menu = (
        "\n=== Меню ===\n"
        "1 — GET по адресу\n"
        "2 — Страна\n"
        "3 — Случайная собака\n"
        "0 — Выход\n"
    )
    while True:
        print(menu)
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("Пока!")
            break
        try:
            if choice == "1":
                data = get(input("Введите URL: ").strip())
                if isinstance(data, dict):
                    print("Ключи ответа:", ", ".join(data))
                print(data)
            elif choice == "2":
                print(country_info(input("Введите страну: ").strip()))
            elif choice == "3":
                print(random_dog())
            else:
                print("Нет такого пункта.")
        except ApiError as exc:
            print(f"Ошибка: {exc}")


if __name__ == "__main__":
    main()
