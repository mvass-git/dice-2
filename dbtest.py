import sqlite3
import faker

fake = faker.Faker()

conn = sqlite3.connect("test.db")
cursor = conn.cursor()

create_table = """
CREATE TABLE IF NOT EXISTS login_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    password TEXT
)
"""

cursor.execute(create_table)

select_all = """
SELECT * FROM login_data
"""

insert_query = """
INSERT INTO login_data (name, password) VALUES (?, ?)
"""

# for i in range(1000):
#     cursor.execute(insert_query, (fake.last_name(), fake.password()))
#     conn.commit()

cursor.execute(select_all)

rows = cursor.fetchall()

for row in rows:
    print(row)

#[(1,2,3,4), (23, 56, 45, 78)]