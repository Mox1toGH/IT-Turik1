import os

from django.core.exceptions import ImproperlyConfigured
from ninja import Router, Schema

router = Router(tags=['archive'], auth=None)
CORRUPTED_ARCHIVE_PASSWORD = os.getenv('CORRUPTED_ARCHIVE_PASSWORD')
if not CORRUPTED_ARCHIVE_PASSWORD:
    raise ImproperlyConfigured('CORRUPTED_ARCHIVE_PASSWORD must be set in the environment.')


class CorruptedArchivePasswordRequest(Schema):
    password: str

class CorruptedArchivePasswordResponse(Schema):
    valid: bool

@router.post(
    '/verify-corrupted-password',
    response=CorruptedArchivePasswordResponse,
    operation_id='verifyCorruptedArchivePassword',
)
def verify_corrupted_archive_password(request, payload: CorruptedArchivePasswordRequest):
    return {
        'valid': bool(CORRUPTED_ARCHIVE_PASSWORD)
        and payload.password == CORRUPTED_ARCHIVE_PASSWORD
    }
