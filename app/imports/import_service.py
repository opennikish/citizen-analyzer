from flask import current_app

from . import import_repository
from app.common.validation_service import validate_citizens


def import_citizens(citizens):
    validate_citizens(citizens)

    bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
    bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')

    return import_repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)
