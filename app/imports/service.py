from . import repository
from werkzeug.exceptions import abort


def _validate_users(citizens):
    relative_cache = {}

    for citizen in citizens:
        # @todo: Check that `citizen.get('citizen_id')` exists
        relative_cache[citizen.get('citizen_id')] = set(citizen['relatives'])
        if not _validate_citizen(citizen):
            abort(400, "Invalid citizen id: {id}".format(id=citizen.get('citizen_id')))

    for citizen in citizens:
        for rel_citizen_id in citizen['relatives']:
            if citizen['citizen_id'] not in relative_cache.get(rel_citizen_id, {}):
                abort(400, "Invalid citizen relations")

    return relative_cache


def _validate_citizen(citizen):
    return True


def import_citizens(citizens):
    relatives_cache = _validate_users(citizens)

    # @todo: Move bulk sizes to config
    return repository.bulk_upload_citizens(citizens, relatives_cache, 100, 100)
