from datetime import datetime

import regex
from werkzeug.exceptions import abort

#  @todo: !! Refactor duplication (`_validate_citizen` and `validate_citizen`)

CITIZEN_REQUIRED_FIELDS = {
    'citizen_id', 'town', 'street', 'building', 'apartment', 'name', 'birth_date', 'gender', 'relatives'
}
HAS_AT_LEAST_ONE_LETTER = regex.compile("\p{L}+")
HAS_AT_LEAST_ONE_NUMBER = regex.compile("\d+")

BASIC_FIELDS = ['town', 'street', 'building']
GENDER_CONSTRAINS = ['male', 'female']


def validate_basic(_str):
    if type(_str) is not str:
        return False
    _str = _str.strip()
    return len(_str) <= 256 and (HAS_AT_LEAST_ONE_LETTER.search(_str) is not None
                                 or HAS_AT_LEAST_ONE_NUMBER.search(_str) is not None)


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


def _validate_citizen(citizen):
    # @todo: Put citizen id for error message: "... , id: {}".format(citizen.get('citizen_id')))

    if len(CITIZEN_REQUIRED_FIELDS ^ set(citizen.keys())) > 0:
        abort(400, "Invalid JSON structure")

    if type(citizen['relatives']) is not list:
        abort(400, "Invalid JSON structure")
    for r_id in citizen['relatives']:
        if type(r_id) is not int:
            abort(400, "Invalid JSON structure")

    # @todo: Refactor this mess
    for field in BASIC_FIELDS:
        if not validate_basic(citizen[field]):
            abort(400, "Invalid citizen")

    if (type(citizen['citizen_id']) is not int) or (citizen['citizen_id'] < 1):
        abort(400, "Invalid citizen")

    if (type(citizen['name']) is not str) or (len(citizen['name'].strip()) >= 256) or (len(citizen['name'].strip()) < 1):
        abort(400, "Invalid citizen")

    if type(citizen['apartment']) is not int or citizen['apartment'] < 0:
        abort(400, "Invalid citizen")

    if type(citizen['gender']) is not str or citizen['gender'].strip() not in GENDER_CONSTRAINS:
        abort(400, "Invalid citizen")

    if type(citizen['birth_date']) is str:
        validate_date(citizen['birth_date'])


def validate_date(date_):
    if type(date_) is not str:
        abort(400, "Invalid date")

    try:
        birth_date = datetime.strptime(date_.strip(), "%d.%m.%Y")
        now = datetime.now()
        if birth_date > now:
            abort(400, "Invalid date")
    except (ValueError, Exception):
        abort(400, "Invalid date")


def validate_citizen(citizen):
    # @todo: Put citizen id for error message: "... , id: {}".format(citizen.get('citizen_id')))

    if len(set(citizen.keys()) - CITIZEN_REQUIRED_FIELDS) > 0:
        abort(400, "Invalid JSON structure")

    if 'citizen_id' in citizen:
        abort(400, "Invalid JSON structure")

    # @todo: Refactor this mess
    for field in CITIZEN_REQUIRED_FIELDS:
        if field not in citizen:
            continue

        if field in BASIC_FIELDS:
            if not validate_basic(citizen[field]):
                abort(400, "Invalid citizen")

        if field == 'name' and (type(citizen['name']) is not str or len(citizen['name'].strip()) >= 256):
            abort(400, "Invalid citizen")

        if field == 'apartment' and (type(citizen['apartment']) is not int or citizen['apartment'] < 0):
            abort(400, "Invalid citizen")

        if field == 'gender' and (
                type(citizen['gender']) is not str or citizen['gender'].strip() not in GENDER_CONSTRAINS):
            abort(400, "Invalid citizen")

        if field == 'birth_date':
            validate_date(citizen['birth_date'])

        if field == 'relatives':
            if type(citizen['relatives']) is not list:
                abort(400, "Invalid JSON structure")
            for r_id in citizen['relatives']:
                if type(r_id) is not int:
                    abort(400, "Invalid JSON structure")
