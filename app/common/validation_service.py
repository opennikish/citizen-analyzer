from datetime import datetime

import regex
from werkzeug.exceptions import abort

# @todo: Completely refactor or use some validation library

CITIZEN_REQUIRED_FIELDS = {
    'citizen_id', 'town', 'street', 'building', 'apartment', 'name', 'birth_date', 'gender', 'relatives'
}
HAS_LETTER = regex.compile("\p{L}+")
HAS_NUMBER = regex.compile("\d+")

BASIC_FIELDS = ['town', 'street', 'building']
GENDER_CONSTRAINS = ['male', 'female']


def validate_citizens(citizens):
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


def validate_citizen(citizen):
    _validate_citizen(citizen, False)


def _validate_citizen(citizen, required_all=True):
    if required_all and len(CITIZEN_REQUIRED_FIELDS ^ set(citizen.keys())) > 0:
        abort(400, "Invalid JSON structure")

    if not required_all and len(set(citizen.keys()) - CITIZEN_REQUIRED_FIELDS) > 0:
        abort(400, "Invalid JSON structure")
        return

    if not required_all and 'citizen_id' in citizen:
        abort(400, "Invalid JSON structure")
        return

    for field in CITIZEN_REQUIRED_FIELDS:
        if (field not in citizen) and not required_all:
            continue

        field_value = citizen[field]

        if field == 'citizen_id':
            _validate_num(field_value)

        if field in BASIC_FIELDS:
            _validate_string(field_value, True)

        if field == 'name':
            _validate_string(field_value)

        if field == 'apartment':
            _validate_num(field_value)

        if field == 'gender' and (
                type(field_value) is not str or field_value not in GENDER_CONSTRAINS):
            abort(400, "Invalid citizen")

        if field == 'birth_date':
            _validate_date(citizen['birth_date'])

        if field == 'relatives':
            _validate_relatives_format(citizen['relatives'])


def _validate_num(value):
    if type(value) is not int:
        abort(400, "Invalid citizen")
    if value < 0:
        abort(400, "Invalid citizen")

    # Corner case: max value for Postgres integer type
    # if value > 2147483647:
    #     abort(400, "Invalid citizen")


def _validate_relatives_format(relatives):
    if type(relatives) is not list:
        abort(400, "Invalid JSON structure")

    for r_id in relatives:
        _validate_num(r_id)


def _validate_date(date_):
    if type(date_) is not str:
        abort(400, "Invalid date")

    try:
        birth_date = datetime.strptime(date_, "%d.%m.%Y")
        now = datetime.now()
        if birth_date > now:
            abort(400, "Invalid date")
    except (ValueError, Exception):
        abort(400, "Invalid date")


def _validate_string(s, check_chars=False):
    if type(s) is not str:
        abort(400, "Invalid citizen")

    if len(s) > 256 or len(s) < 1:
        abort(400, "Invalid citizen")

    if check_chars and HAS_LETTER.search(s) is None and HAS_NUMBER.search(s) is None:
        abort(400, "Invalid citizen")
