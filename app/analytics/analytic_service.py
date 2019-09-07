from ..common.base_service import get_citizens as _get_citizens, get_citizen_relatives as _get_citizen_relatives, \
    get_relatives as _get_relatives


def get_citizens(import_id, fields=None, with_relatives=True):
    return _get_citizens(import_id=import_id, fields=fields, with_relatives=with_relatives)


def get_relatives(import_id):
    relatives = _get_relatives(import_id)
    relatives_hm = {}
    for relative in relatives:
        citizen_id = relative['citizen_id']
        if relatives_hm.get(citizen_id):
            relatives_hm.get(citizen_id).append(relative['relative_citizen_id'])
        else:
            relatives_hm[citizen_id] = [relative['relative_citizen_id']]

    return relatives_hm
