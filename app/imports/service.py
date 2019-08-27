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
    verify_table_exists("import_{}".format(import_id))
    validate_citizen(citizen)

    if 'relatives' in citizen and repository.has_not_existing_citizens(citizen['relatives'], import_id, citizen_id):
        abort(400, "Non existing citizen IDs")

    # @todo: Get citizen update it

    current_rel_ids = repository.get_citizen_relatives(import_id, citizen_id)

    new_rel_ids = set(citizen['relatives'])

    if current_rel_ids == new_rel_ids:
        return repository.get_citizen(import_id, citizen_id)

    to_add_rel_ids = new_rel_ids - current_rel_ids
    to_delete_rel_ids = current_rel_ids - new_rel_ids

    if to_delete_rel_ids:
        repository.delete_citizen_relatives(import_id, citizen_id, tuple(to_delete_rel_ids))

    if to_add_rel_ids:
        new_rels = [(citizen_id, rel_id) for rel_id in to_add_rel_ids]
        new_rels.extend([(rel_id, citizen_id) for rel_id in to_add_rel_ids])
        repository.add_citizen_relatives(import_id, citizen_id, tuple(new_rels))

    return repository.get_citizen(import_id, citizen_id)


def get_citizens(import_id):
    verify_table_exists("import_{}".format(import_id))

    return repository.get_citizens(import_id)


def verify_table_exists(table_name):
    if not repository.is_table_exists(table_name):
        abort(404, 'Resource not found')
