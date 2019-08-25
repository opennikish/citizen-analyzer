from flask import current_app
from werkzeug.exceptions import abort

from . import repository
from .validation_service import validate_citizens, validate_citizen


def import_citizens(citizens):
    validate_citizens(citizens)

    bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
    bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')

    return repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)


def update_citizen(citizen, import_id, citizen_id):
    validate_citizen(citizen)

    if 'relatives' in citizen and repository.has_not_existing_citizens(citizen['relatives'], import_id, citizen_id):
        abort(400, "Non existing citizen IDs")
