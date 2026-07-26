"""
Конфигурация ASGI для проекта todo_project.

Этот файл предоставляет ASGI-объект `application` на уровне модуля.

Для получения дополнительной информации см.
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_project.settings')

application = get_asgi_application()
