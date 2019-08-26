import unittest
from werkzeug.exceptions import HTTPException, BadRequest
from app.imports.validation_service import validate_citizens


class ValidationTestCase(unittest.TestCase):
    def setUp(self):
        self.citizen = {
            'citizen_id': 1,
            'town': 'Москва',
            'street': 'Льва Толстого',
            'building': '16к7стр5',
            'apartment': 7,
            'name': 'Вася Пупкин',
            'birth_date': '01.04.1991',
            'gender': 'male',
            'relatives': []
        }

    def test_invalid_number_field(self):
        number_fields = ['citizen_id', 'apartment']
        invalid_numbers = [-5, 0, [], {}, "", "5"]
        self.__assert_validation_failed(number_fields, invalid_numbers)

    def test_valid_numbers(self):
        number_fields = ['citizen_id', 'apartment']
        valid_numbers = [999999999999999999999999999999, 1]

        self.__assert_validation_passed(number_fields, valid_numbers)

    def test_invalid_strings(self):
        string_fields = ['town', 'street', 'building']

        # @todo: ['', {}, [], 0, 123, None, -4, '4'], len 256
        invalid_strings = ['_', '-', '.', '""', '!!!', '$$']

        self.__assert_validation_failed(string_fields, invalid_strings)

    def test_valid_strings(self):
        # @todo: len 256
        string_fields = ['town', 'street', 'building']
        valid_values = ['[a]', 'abc1', '1abc', '16к7стр5']

        self.__assert_validation_passed(string_fields, valid_values)

    # ['', {}, [], 0, 123, None, -4, '4']
    def test_invalid_name(self):
        string_fields = ['name']

        # @todo: ['', {}, [], 0, 123, None, -4, '4'], len 256
        # invalid_strings = ['', {}, [], 0, 123, None, -4, '4']
        invalid_strings = ['']

        self.__assert_validation_failed(string_fields, invalid_strings)

    def test_valid_name(self):
        string_fields = ['name']
        invalid_strings = ['abc', '...', '!', '@', '1']
        self.__assert_validation_passed(string_fields, invalid_strings)

    # generate today, 31.02.2019
    # ['', {}, [], 0, 123, None, -4, '4']
    def test_invalid_date(self):
        string_fields = ['birth_date']

        # @todo: ['', {}, [], 0, 123, None, -4, '4']
        # generate today + 1
        invalid_dates = ['31.02.2019', '27.08.2019']
        self.__assert_validation_failed(string_fields, invalid_dates)

    def test_valid_date(self):
        string_fields = ['birth_date']

        # @todo: [25.08.2019] - generate today, [31.12.2000]
        # generate today + 1
        valid_dates = ['25.08.2019', '31.12.2000', '26.08.2019']
        self.__assert_validation_passed(string_fields, valid_dates)

    def test_invalid_gender(self):
        # @todo: ['malefe', 123, {}, [], "", 'abc']
        #     # ['', {}, [], 0, 123, None, -4, '4']
        number_fields = ['gender']
        invalid_values = ['malefe']
        self.__assert_validation_failed(number_fields, invalid_values)

    def test_valid_gender(self):
        number_fields = ['gender']
        valid_values = ['male', 'female']
        self.__assert_validation_passed(number_fields, valid_values)

    def test_invalid_relatives_format(self):
        fields = ['relatives']
        invalid_values = ['', {}, 0, 123, None, -4, '4', ['a', 'b', 'c'], ['1', '2', '3']]
        self.__assert_validation_failed(fields, invalid_values)

    def test_valid_relatives_format(self):
        fields = ['relatives']
        valid_values = [[]]
        self.__assert_validation_passed(fields, valid_values)

    def __assert_validation_passed(self, fields, values):
        for field in fields:
            for value in values:
                self.citizen[field] = value
                self.__asert_not_raises(self.citizen)

    def __assert_validation_failed(self, fields, values):
        for field in fields:
            for invalid_value in values:
                self.citizen[field] = invalid_value
                self.__asert_raises(self.citizen)

    def __asert_raises(self, citizen):
        with self.assertRaises(BadRequest) as http_error:
            validate_citizens([citizen])
            self.assertEqual(http_error.exception.code, 400)

    def __asert_not_raises(self, citizen):
        try:
            validate_citizens([citizen])
        except BadRequest:
            self.fail('BadRequest for valid citizen id')
