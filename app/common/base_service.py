from werkzeug.exceptions import abort
from .base_repository import BaseRepository


class BaseService:
    def __init__(self, repository: BaseRepository):
        self.repository = repository

    def verify_table_exists(self, table_name):
        if not self.repository.is_table_exists(table_name):
            abort(404, 'Resource not found')

    def get_citizens(self, import_id, fields=None, with_relatives=True):
        self.verify_table_exists("import_{}".format(import_id))

        return self.repository.get_citizens(import_id, fields, with_relatives)

    def get_citizen_relatives(self, citizen_id, import_id):
        current_relative_ids = self.repository.get_citizen_relatives(import_id, citizen_id)
        return current_relative_ids

    def get_relatives(self, import_id):
        relative_ids = self.repository.get_relatives(import_id)
        return relative_ids
