#!/usr/bin/env python3
"""Команда управления учебным Django-проектом."""
import os
import sys

def main():
    # Локальная CLI по умолчанию; на хостинге явно задаём DJANGO_DEBUG=0.
    os.environ.setdefault('DJANGO_DEBUG', '1')
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            'Django не установлен. Выполните: python3 -m pip install -r requirements.txt'
        ) from exc
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
