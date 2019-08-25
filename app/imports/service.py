import regex
from werkzeug.exceptions import abort
from datetime import datetime
from flask import current_app

from . import repository

CITIZEN_REQUIRED_FIELDS = {
    'citizen_id', 'town', 'street', 'building', 'apartment', 'name', 'birth_date', 'gender', 'relatives'
}
HAS_AT_LEAST_ONE_LETTER = regex.compile("\p{L}+")
HAS_AT_LEAST_ONE_NUMBER = regex.compile("\d+")

BASIC_FIELDS = ['town', 'street', 'building']
GENDER_CONSTRAINS = ['male', 'female']


def validate_basic(_str):
    return type(_str) is str and len(_str) <= 256 and (HAS_AT_LEAST_ONE_LETTER.search(_str) is not None
                                                       or HAS_AT_LEAST_ONE_NUMBER.search(_str) is not None)


def _validate_users(citizens):
    relative_cache = {}

    for citizen in citizens:
        _validate_citizen(citizen)
        relative_cache[citizen.get('citizen_id')] = set(citizen['relatives'])

    for citizen in citizens:
        for rel_citizen_id in citizen['relatives']:
            if citizen['citizen_id'] not in relative_cache.get(rel_citizen_id, {}):
                abort(400, "Invalid citizen relations")

    if len(relative_cache) < len(citizens):
        abort(400, "Citizen IDs must be unique")


def _validate_citizen(citizen):
    # @todo: Put citizen id for error message: "... , id: {}".format(citizen.get('citizen_id')))

    if len(CITIZEN_REQUIRED_FIELDS ^ set(citizen.keys())) > 0:
        abort(400, "Invalid JSON structure")

    # @todo: Refactor this mess
    for field in BASIC_FIELDS:
        if not validate_basic(field.strip()):
            abort(400, "Invalid citizen")

        if type(citizen['name']) is not str or len(citizen['name'].strip()) >= 256:
            abort(400, "Invalid citizen")

        if type(citizen['apartment']) is not int or citizen['apartment'] < 0:
            abort(400, "Invalid citizen")

        if type(citizen['gender']) is not str or citizen['gender'].strip() not in GENDER_CONSTRAINS:
            abort(400, "Invalid citizen")

        if type(citizen['birth_date']) is str:
            try:
                birth_date = datetime.strptime(citizen['birth_date'].strip(), "%d.%m.%Y")
                now = datetime.now()
                if birth_date > now:
                    abort(400, "Invalid date")
            except (ValueError, Exception):
                abort(400, "Invalid date")


def import_citizens(citizens):
    _validate_users(citizens)

    bulk_citizen_count = current_app.config.get('IMPORT_BULK_CITIZEN_COUNT')
    bulk_relatives_count = current_app.config.get('IMPORT_BULK_RELATIVES_COUNT')
    return repository.bulk_upload_citizens(citizens, bulk_citizen_count, bulk_relatives_count)
