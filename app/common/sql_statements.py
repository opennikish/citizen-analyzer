INSERT_RELATIVES_SQL = '''INSERT INTO relatives_{} (citizen_id, relative_citizen_id) VALUES %s'''

IS_TABLE_EXISTS = '''SELECT table_name FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = '{}';'''
