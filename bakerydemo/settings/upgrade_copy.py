# 판 올리기 확인용 설정: 실제 DB(bakerydemodb) 대신 키트 폴더의 사본을 쓴다.
# 사본 만들기(사람): Copy-Item ..\backup\bakerydemodb.legacy ..\backup\bakerydemodb.upgrade
# 쓰는 법: manage.py <명령> --settings=bakerydemo.settings.upgrade_copy
import os

from .dev import *  # noqa: F403, F401
from .base import BASE_DIR

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(os.path.dirname(BASE_DIR), 'backup', 'bakerydemodb.upgrade'),
    }
}
