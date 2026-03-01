import sqlite3

def create_database():
    conn = sqlite3.connect('market.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Vacancy (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        company TEXT,
        url TEXT UNIQUE NOT NULL,
        grade TEXT,
        salary_min INTEGER,
        salary_max INTEGER,
        parsed_date DATE,
        raw_text TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Technology (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        category TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS VacancySkill (
        vacancy_id INTEGER,
        tech_id INTEGER,
        is_mandatory BOOLEAN,
        FOREIGN KEY(vacancy_id) REFERENCES Vacancy(id),
        FOREIGN KEY(tech_id) REFERENCES Technology(id),
        PRIMARY KEY(vacancy_id, tech_id)
    )
    ''')

    conn.commit()
    conn.close()
    print("Архітектура оновлена: Захист від дублікатів активовано.")

if __name__ == '__main__':
    create_database()