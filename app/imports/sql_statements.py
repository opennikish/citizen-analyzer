CREATE_IMPORT_TABLE_SQL = '''CREATE TABLE import_{id}
(
    citizen_id integer UNIQUE NOT NULL PRIMARY KEY CHECK (citizen_id > 0),        
    town       VARCHAR(256) NOT NULL,
    street     VARCHAR(256) NOT NULL,
    building   VARCHAR(256) NOT NULL,
    apartment  integer NOT NULL CHECK (apartment > 0),
    name       VARCHAR(256) NOT NULL,
    birth_date VARCHAR(256) NOT NULL,
    gender     GENDER NOT NULL
);'''

CREATE_RELATIVES_TABLE_SQL = '''CREATE TABLE relatives_{id}
(
  citizen_id integer NOT NULL,
  relative_citizen_id integer NOT NULL,  

  PRIMARY KEY (citizen_id, relative_citizen_id),

  CONSTRAINT relatives_{id}_citizen_id_fkey FOREIGN KEY (citizen_id)
      REFERENCES import_{id} (citizen_id) MATCH SIMPLE
      ON UPDATE NO ACTION ON DELETE NO ACTION,

  CONSTRAINT relatives_{id}_relative_citizen_id_fkey FOREIGN KEY (relative_citizen_id)
      REFERENCES import_{id} (citizen_id) MATCH SIMPLE
      ON UPDATE NO ACTION ON DELETE NO ACTION    
);'''

INSERT_CITIZENS_SQL = '''INSERT INTO {} (citizen_id, town, street, building, apartment, name, birth_date, gender) 
VALUES %s'''

INSERT_CITIZENS_MAPPER_TEMPLATE = '(%(citizen_id)s, %(town)s, %(street)s, %(building)s, %(apartment)s, %(name)s,' \
                                  ' %(birth_date)s, %(gender)s)'
