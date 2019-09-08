import injector
import flask_injector

from .import_service import ImportService
from .import_repository import ImportRepository


class ImportRepositoryProvider(injector.Module):
    def configure(self, binder):
        binder.bind(ImportRepository, to=self.create, scope=flask_injector.singleton)

    def create(self):
        return ImportRepository()


class ImportServiceProvider(injector.Module):
    def configure(self, binder):
        binder.bind(ImportService, to=self.create, scope=flask_injector.singleton)

    @injector.inject
    def create(self, import_repository: ImportRepository):
        return ImportService(import_repository)


providers = [ImportServiceProvider, ImportRepositoryProvider]
