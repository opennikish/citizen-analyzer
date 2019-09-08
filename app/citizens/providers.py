import injector
import flask_injector

from .citizen_service import CitizenService
from .citizen_repository import CitizenRepository


class CitizenRepositoryProvider(injector.Module):
    def configure(self, binder):
        binder.bind(CitizenRepository, to=self.create, scope=flask_injector.singleton)

    def create(self):
        return CitizenRepository()


class CitizenServiceProvider(injector.Module):
    def configure(self, binder):
        binder.bind(CitizenService, to=self.create, scope=flask_injector.singleton)

    @injector.inject
    def create(self, citizen_repository: CitizenRepository):
        return CitizenService(citizen_repository)


providers = [CitizenRepositoryProvider, CitizenServiceProvider]
