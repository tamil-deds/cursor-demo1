#!/usr/bin/env python
import os
import sys

SETTINGS_BY_ENV = {
    "dev": "config.settings.dev",
    "test": "config.settings.test",
    "prod": "config.settings.prod",
}


def main():
    env_name = os.environ.get("DJANGO_ENV", "dev")
    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        os.environ.get("DJANGO_SETTINGS_MODULE", SETTINGS_BY_ENV.get(env_name, "config.settings.dev")),
    )
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
