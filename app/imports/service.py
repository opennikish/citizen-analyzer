from flask import current_app

from . import repository

from .validation_service import validate_users


def import_citizens(citizens):
    validate_users(citizens)

    bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
    bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')

    return repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)
