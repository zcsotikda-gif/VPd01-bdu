"""Небольшой HTTP-клиент: одна точка выхода для GET-запросов.

Идея из урока: раз за ответом стоит всегда одна и та же логика
(запрос -> проверка статуса -> JSON), её выносят в отдельный модуль.
"""

import requests

DEFAULT_TIMEOUT = 10


class ApiError(Exception):
    """Человекочитаемая ошибка: её текст можно показывать пользователю."""


def get(
    url: str,
    params: dict | None = None,
    timeout: int = DEFAULT_TIMEOUT,
    headers: dict | None = None,
) -> dict:
    """GET-запрос, возвращает тело ответа как dict.

    Любая проблема (сеть, таймаут, статус != 200, не-JSON) превращается
    в ApiError с понятным текстом — вызывающий код не ловит стек-трейсы.
    """
    try:
        response = requests.get(url, params=params, timeout=timeout, headers=headers)
    except requests.Timeout:
        raise ApiError(f"Сервер не ответил за {timeout} секунд: {url}")
    except requests.ConnectionError:
        raise ApiError("Нет соединения с сервером. Проверьте интернет.")
    except requests.RequestException as exc:
        raise ApiError(f"Ошибка запроса: {exc}")

    if response.status_code != 200:
        raise ApiError(
            f"Сервер вернул статус {response.status_code} для {response.url}"
        )

    try:
        return response.json()
    except ValueError:
        raise ApiError("Ответ не является JSON — проверьте адрес запроса.")


def pick(data: dict, *keys) -> dict:
    """Выделяет из ответа только нужные поля (2–3 ключевых, как в задании)."""
    return {key: data[key] for key in keys if key in data}
