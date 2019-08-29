from flask import current_app
from werkzeug.exceptions import abort

from . import repository
from .validation_service import validate_citizens, validate_citizen


def import_citizens(citizens):
    validate_citizens(citizens)

    bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
    bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')

    return repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)


def update_citizen(new_citizen, import_id, citizen_id):
    verify_table_exists("import_{}".format(import_id))
    validate_citizen(new_citizen)

    new_citizen_without_relatives = {k: new_citizen[k] for k in new_citizen if k != 'relatives'}
    citizen = repository.get_citizen(import_id, citizen_id)
    citizen_without_id = {k: citizen[k] for k in citizen if k != 'citizen_id'}

    is_citizen_dirty = False

    if _is_citizen_dirty(citizen_without_id, new_citizen_without_relatives):
        is_citizen_dirty = True
        _update_citizen(import_id, citizen, new_citizen_without_relatives)

    if 'relatives' in new_citizen:
        if repository.has_not_existing_citizens(new_citizen['relatives'], import_id, citizen_id):
            abort(400, "Non existing citizen IDs")
        new_relative_ids = set(new_citizen['relatives'])
        is_citizen_dirty = True
        current_relative_ids = repository.get_citizen_relatives(import_id, citizen_id)
        if current_relative_ids != new_relative_ids:
            _update_relatives(import_id, citizen_id, current_relative_ids, new_relative_ids)

    return repository.get_citizen(import_id, citizen_id, True) if is_citizen_dirty else new_citizen


def _is_citizen_dirty(citizen_without_id, new_citizen_without_relatives):
    changed_fields = {k: v for k, v in new_citizen_without_relatives.items()
                      if new_citizen_without_relatives.get(k) and
                      new_citizen_without_relatives[k] != citizen_without_id[k]}

    return len(changed_fields) > 0


def _update_citizen(import_id, citizen, new_citizen):
    new_field_values = {k: v for k, v in new_citizen.items() if new_citizen[k] != citizen[k] and k != 'citizen_id'}
    repository.update_citizen(import_id, citizen['citizen_id'], new_field_values)


def _update_relatives(import_id, citizen_id, current_rel_ids, new_rel_ids):
    to_add_rel_ids = new_rel_ids - current_rel_ids
    to_delete_rel_ids = current_rel_ids - new_rel_ids
    if to_delete_rel_ids:
        repository.delete_citizen_relatives(import_id, citizen_id, tuple(to_delete_rel_ids))
    if to_add_rel_ids:
        new_rels = [(citizen_id, rel_id) for rel_id in to_add_rel_ids]
        new_rels.extend([(rel_id, citizen_id) for rel_id in to_add_rel_ids])
        repository.add_citizen_relatives(import_id, citizen_id, tuple(new_rels))


def get_citizens(import_id):
    verify_table_exists("import_{}".format(import_id))

    return repository.get_citizens(import_id)


def verify_table_exists(table_name):
    if not repository.is_table_exists(table_name):
        abort(404, 'Resource not found')
