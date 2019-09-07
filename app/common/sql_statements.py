INSERT_RELATIVES_SQL = '''INSERT INTO relatives_{} (citizen_id, relative_citizen_id) VALUES %s'''

IS_TABLE_EXISTS = '''SELECT table_name FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = '{}';'''

GET_CITIZENS_SQL_WITH_RELATIVES = '''SELECT {fields},
    array(select relative_citizen_id from relatives_{import_id} as r where r.citizen_id = i.citizen_id) as relatives 
    FROM import_{import_id} as i;'''

GET_CITIZENS_WITHOUT_RELATIVES = '''SELECT {fields} FROM import_{import_id};'''

GET_RELATIVE_IDS = '''SELECT relative_citizen_id FROM relatives_{import_id} WHERE citizen_id = {citizen_id};'''

GET_RELATIVE_IDS_ALL = '''SELECT citizen_id, relative_citizen_id FROM relatives_{import_id};'''
