from collections import Counter
from ..common.base_service import BaseService


class AnalyticService(BaseService):
    def __init__(self, repository):
        super().__init__(repository)

    def generate_gift_stat(self, import_id):
        self.verify_table_exists("import_{}".format(import_id))
        citizens = self.get_citizens(import_id, fields=['citizen_id, birth_date'], with_relatives=False)
        relatives_hm = self._get_relatives_hm(import_id)

        gift_stat = {month: [] for month in range(1, 13)}

        self._assign_dates(citizens, relatives_hm)
        self._calc_gift_stat(gift_stat, relatives_hm)

        return gift_stat

    def get_citizen_ages_group_by_town(self, import_id):
        return self.repository.get_citizen_ages_group_by_town(import_id)

    def _get_relatives_hm(self, import_id):
        relatives = self.get_relatives(import_id)
        relatives_hm = {}
        for relative in relatives:
            citizen_id = relative['citizen_id']
            if relatives_hm.get(citizen_id):
                relatives_hm.get(citizen_id).get('relatives').append(relative['relative_citizen_id'])
            else:
                relatives_hm[citizen_id] = {'relatives': [relative['relative_citizen_id']]}

        return relatives_hm

    def _assign_dates(self, citizens, relatives_hm):
        for citizen in citizens:
            citizen_id = citizen['citizen_id']
            if citizen_id in relatives_hm:
                relatives_hm[citizen_id]['birth_date'] = citizen['birth_date']

    def _calc_gift_stat(self, gift_stat, relatives_hm):
        for citizen_id in relatives_hm:
            relatives = relatives_hm[citizen_id]['relatives']

            gift_counter = Counter()

            for relative_id in relatives:
                relative_birth_date = relatives_hm[relative_id]['birth_date']
                month = int(relative_birth_date.split('.')[1])
                gift_counter[month] += 1

            for month, count in gift_counter.items():
                gift_stat[month].append({'citizen_id': citizen_id, 'presents': count})
