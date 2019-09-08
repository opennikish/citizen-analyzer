from ..common.base_service import BaseService


class AnalyticService(BaseService):
    def __init__(self, repository):
        super().__init__(repository)

    def get_relatives_hm(self, import_id):
        relatives = self.get_relatives(import_id)
        relatives_hm = {}
        for relative in relatives:
            citizen_id = relative['citizen_id']
            if relatives_hm.get(citizen_id):
                relatives_hm.get(citizen_id).append(relative['relative_citizen_id'])
            else:
                relatives_hm[citizen_id] = [relative['relative_citizen_id']]

        return relatives_hm
