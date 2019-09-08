import injector
import flask_injector

from .analytic_service import AnalyticService
from .analytic_repository import AnalyticRepository


class AnalyticRepositoryProvider(injector.Module):
    def configure(self, binder):
        binder.bind(AnalyticRepository, to=self.create, scope=flask_injector.singleton)

    def create(self):
        return AnalyticRepository()


class AnalyticServiceProvider(injector.Module):
    def configure(self, binder):
        binder.bind(AnalyticService, to=self.create, scope=flask_injector.singleton)

    @injector.inject
    def create(self, analytic_repository: AnalyticRepository):
        return AnalyticService(analytic_repository)


providers = [AnalyticRepositoryProvider, AnalyticServiceProvider]
