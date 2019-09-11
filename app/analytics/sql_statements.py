GET_CITIZEN_AGES_GROUP_BY_TOWN = '''select town, array( 
  select date_part('year', age(current_date at time zone 'UTC', to_date(birth_date,'DD.MM.YYYY'))) 
  from import_{import_id} as s
  where i.town = s.town
) as age from import_{import_id} as i
group by town;'''
