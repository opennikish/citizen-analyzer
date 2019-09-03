from werkzeug.exceptions import abort

from . import citizen_repository
from app.common.validation_service import validate_citizen


def update_citizen(new_citizen, import_id, citizen_id):
    verify_table_exists("import_{}".format(import_id))
    validate_citizen(new_citizen)

    citizen = citizen_repository.get_citizen(import_id, citizen_id)
    if not citizen:
        abort(404, "Citizen not found")

    new_citizen_without_relatives = {k: new_citizen[k] for k in new_citizen if k != 'relatives'}

    citizen_without_id = {k: citizen[k] for k in citizen if k != 'citizen_id'}

    if _is_citizen_dirty(citizen_without_id, new_citizen_without_relatives):
        _update_citizen(import_id, citizen, new_citizen_without_relatives)

    if 'relatives' in new_citizen:
        update_relatives(new_citizen, import_id, citizen_id)

    return citizen_repository.get_citizen(import_id, citizen_id, True)


def update_relatives(new_citizen, import_id, citizen_id):
    if citizen_repository.has_not_existing_citizens(new_citizen['relatives'], import_id, citizen_id):
        abort(400, "Non existing citizen IDs")
    new_relative_ids = set(new_citizen['relatives'])
    current_relative_ids = citizen_repository.get_citizen_relatives(import_id, citizen_id)
    if current_relative_ids != new_relative_ids:
        _update_relatives(import_id, citizen_id, current_relative_ids, new_relative_ids)


def _is_citizen_dirty(citizen_without_id, new_citizen_without_relatives):
    changed_fields = {k: v for k, v in new_citizen_without_relatives.items()
                      if new_citizen_without_relatives.get(k) and
                      new_citizen_without_relatives[k] != citizen_without_id[k]}

    return len(changed_fields) > 0


def _update_citizen(import_id, citizen, new_citizen):
    new_field_values = {k: v for k, v in new_citizen.items() if new_citizen[k] != citizen[k] and k != 'citizen_id'}
    citizen_repository.update_citizen(import_id, citizen['citizen_id'], new_field_values)


def _update_relatives(import_id, citizen_id, current_rel_ids, new_rel_ids):
    to_add_rel_ids = new_rel_ids - current_rel_ids
    to_delete_rel_ids = current_rel_ids - new_rel_ids
    if to_delete_rel_ids:
        citizen_repository.delete_citizen_relatives(import_id, citizen_id, tuple(to_delete_rel_ids))
    if to_add_rel_ids:
        new_rels = [(citizen_id, rel_id) for rel_id in to_add_rel_ids]
        new_rels.extend([(rel_id, citizen_id) for rel_id in to_add_rel_ids])
        citizen_repository.add_citizen_relatives(import_id, citizen_id, tuple(new_rels))


def get_citizens(import_id):
    verify_table_exists("import_{}".format(import_id))

    return citizen_repository.get_citizens(import_id)


def verify_table_exists(table_name):
    if not citizen_repository.is_table_exists(table_name):
        abort(404, 'Resource not found')
