from flask import current_app

from app.common.validation_service import validate_citizens
from app.common.base_service import BaseService
from .import_repository import ImportRepository


class ImportService(BaseService):
    def __init__(self, repository: ImportRepository):
        super().__init__(repository)
        # super(BaseService, self).__init__()
        # self.repository = repository

    def import_citizens(self, citizens):
        validate_citizens(citizens)

        bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
        bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')

        return self.repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)
