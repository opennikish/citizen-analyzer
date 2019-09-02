GET_RELATIVE_IDS = '''SELECT relative_citizen_id FROM relatives_{import_id}
    WHERE citizen_id = {citizen_id};'''

DELETE_RELATIVE_IDS = '''DELETE FROM relatives_{import_id}
WHERE (citizen_id = {citizen_id} AND relative_citizen_id IN %s )
OR (citizen_id IN %s AND relative_citizen_id={citizen_id});'''

ADD_RELATIVES_SQL = '''INSERT INTO relatives_{import_id} VALUES %s;'''

GET_CITIZEN_SQL = '''SELECT * 
    FROM import_{import_id} as i
    WHERE i.citizen_id = {citizen_id};'''

GET_CITIZEN_SQL_WITH_RELATIVES = '''SELECT citizen_id, town, street, building, apartment, name, birth_date, gender,
    array(select relative_citizen_id from relatives_{import_id} as r where r.citizen_id = i.citizen_id) as relatives 
    FROM import_{import_id} as i
    WHERE i.citizen_id = {citizen_id};'''

GET_CITIZENS_SQL_WITH_RELATIVES = '''SELECT citizen_id, town, street, building, apartment, name, birth_date, gender,
    array(select relative_citizen_id from relatives_{import_id} as r where r.citizen_id = i.citizen_id) as relatives 
    FROM import_{import_id} as i;'''

IS_TABLE_EXISTS = '''SELECT table_name
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME = '{}';'''

UPDATE_CITIZEN_SQL = '''UPDATE import_{import_id}
SET {updated_params_string}
WHERE citizen_id = {citizen_id};'''