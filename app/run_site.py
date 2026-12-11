#!/usr/bin/env python3
"""Serve the Pitwall static site using only Python's standard library."""

from __future__ import annotations

import argparse
import functools
import http.server
import webbrowser
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Запустить сайт Pitwall локально.")
    parser.add_argument("--host", default="127.0.0.1", help="Адрес прослушивания")
    parser.add_argument("--port", type=int, default=8765, help="Начальный порт")
    args = parser.parse_args()

    site_dir = Path(__file__).resolve().parent / "site"
    if not (site_dir / "index.html").is_file():
        parser.error(f"Не найдена папка сайта: {site_dir}")

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(site_dir),
    )

    server = None
    for port in range(args.port, args.port + 21):
        try:
            server = http.server.ThreadingHTTPServer((args.host, port), handler)
            break
        except OSError:
            continue

    if server is None:
        print(f"Не удалось найти свободный порт в диапазоне {args.port}–{args.port + 20}.")
        return 1

    url = f"http://{args.host}:{server.server_port}/"
    print(f"Pitwall запущен: {url}")
    print("Для остановки нажмите Ctrl+C.")
    try:
        webbrowser.open(url)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
