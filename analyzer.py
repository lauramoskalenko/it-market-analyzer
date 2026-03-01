import sqlite3
import spacy

def setup_nlp():
    print("Завантаження лінгвістичного ядра (spaCy)...")
    nlp = spacy.load("en_core_web_sm")
    
    ruler = nlp.add_pipe("entity_ruler", before="ner")
    
    tech_skills = [
        "Python", "Django", "Flask", "FastAPI", "SQL", "PostgreSQL", 
        "MySQL", "NoSQL", "MongoDB", "Redis", "Docker", "Kubernetes", 
        "AWS", "GCP", "Azure", "Git", "Linux", "CI/CD", "JavaScript", 
        "TypeScript", "React", "Machine Learning", "AI", "LLM"
    ]
    
    patterns = [{"label": "TECH_SKILL", "pattern": [{"LOWER": skill.lower()}]} for skill in tech_skills]
    patterns.append({"label": "TECH_SKILL", "pattern": [{"LOWER": "ai"}, {"IS_PUNCT": True, "OP": "?"}, {"LOWER": "ml"}]})
    
    ruler.add_patterns(patterns)
    return nlp

def run_analyzer_max():
    nlp = setup_nlp()
    
    print("З'єднання з БД (Режим жорсткої транзакції)...")
    with sqlite3.connect('market.db') as conn:
        cursor = conn.cursor()
        
        # беремо лише валідні тексти вакансій
        cursor.execute("SELECT id, title, raw_text FROM Vacancy WHERE raw_text NOT LIKE 'Помилка%'")
        vacancies = cursor.fetchall()
        
        if not vacancies:
            print("База порожня. Немає що аналізувати.")
            return

        skills_found_total = 0

        for vac_id, title, text in vacancies:
            doc = nlp(text)
            
            # Витягуємо навички у верхньому регістрі
            found_skills = set([ent.text.upper() for ent in doc.ents if ent.label_ == "TECH_SKILL"])
            
            for skill in found_skills:
                cursor.execute('INSERT OR IGNORE INTO Technology (name, category) VALUES (?, ?)', (skill, 'Hard Skill'))
                
                cursor.execute("SELECT id FROM Technology WHERE name = ?", (skill,))
                tech_result = cursor.fetchone()
                
                if tech_result:
                    tech_id = tech_result[0]
                    # зв'язок між вакансією та навичкою
                    cursor.execute('''
                        INSERT OR IGNORE INTO VacancySkill (vacancy_id, tech_id, is_mandatory)
                        VALUES (?, ?, ?)
                    ''', (vac_id, tech_id, True))
                    skills_found_total += 1

        conn.commit()
        print(f"\nДані збережені на диск. Знайдено зв'язків: {skills_found_total}")

if __name__ == '__main__':
    run_analyzer_max()