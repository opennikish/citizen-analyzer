from werkzeug.exceptions import abort
from . import base_repository


def verify_table_exists(table_name):
    if not base_repository.is_table_exists(table_name):
        abort(404, 'Resource not found')


def get_citizens(import_id, fields=None, with_relatives=True):
    verify_table_exists("import_{}".format(import_id))

    return base_repository.get_citizens(import_id, fields, with_relatives)


def get_citizen_relatives(citizen_id, import_id):
    current_relative_ids = base_repository.get_citizen_relatives(import_id, citizen_id)
    return current_relative_ids


def get_relatives(import_id):
    relative_ids = base_repository.get_relatives(import_id)
    return relative_ids
