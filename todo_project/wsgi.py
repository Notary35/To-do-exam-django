"""
Конфигурация WSGI для проекта todo_project.

Этот файл предоставляет WSGI-объект `application` на уровне модуля.

Для получения дополнительной информации см.
https://docs.djangoproject.com/en/6.0/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_project.settings')

application = get_wsgi_application()
