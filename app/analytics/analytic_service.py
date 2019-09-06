from ..common.base_service import get_citizens as _get_citizens


def get_citizens(import_id, fields=None, with_relatives=True):
    return _get_citizens(import_id=import_id, fields=fields, with_relatives=with_relatives)
