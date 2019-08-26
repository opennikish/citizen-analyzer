# @todo: Tests for updating citizen:
# 1. Call import, save import_id to variable
# 2. Call citizen update (failed/success cases)

# If rows more then 1 - invalid relatives found
# SELECT * FROM relatives_9 as r
#     WHERE r.relative_citizen_id NOT IN (
#         SELECT sub.citizen_id FROM relatives_9 as sub
#         WHERE sub.citizen_id = r.relative_citizen_id
#         AND sub.relative_citizen_id = r.citizen_id
#     )
# limit 1;
