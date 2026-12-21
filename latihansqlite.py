import sqlite3

conn = sqlite3.connect('latihan.db')
cursorObj = conn.cursor()
cursorObj.execute('''
    INSERT INTO alamat (nama, alamat) VALUES ('Farros', 'Kudus');
''')

conn.commit()
conn.close()