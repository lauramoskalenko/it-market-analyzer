import sqlite3
import pandas as pd
from itertools import combinations
from collections import Counter

def calculate_jaccard_index():
    print("Запуск аналітичного ядра: Розрахунок Індексу Жаккара...")
    
    with sqlite3.connect('market.db') as conn:
        query = '''
            SELECT v.id, t.name 
            FROM Vacancy v
            JOIN VacancySkill vs ON v.id = vs.vacancy_id
            JOIN Technology t ON vs.tech_id = t.id
        '''
        df_raw = pd.read_sql_query(query, conn)

    if df_raw.empty:
        print("Помилка: Немає даних для аналізу.")
        return

    # зорахунок абсолютної частоти кожної навички (знаменник для формули)
    skill_counts = df_raw['name'].value_counts().to_dict()

    # групуємо навички по вакансіях (створюємо множини)
    vacancy_skills = df_raw.groupby('id')['name'].apply(lambda x: sorted(list(set(x)))).to_dict()

    # розрахунок перетину - скільки разів вони зустрічалися разом
    pair_counts = Counter()
    for skills in vacancy_skills.values():
        if len(skills) > 1:
            pair_counts.update(combinations(skills, 2))

    # розрахунок Індексу Жаккара для кожної пари
    jaccard_data = []
    for (skill1, skill2), intersection in pair_counts.items():
        count1 = skill_counts[skill1]
        count2 = skill_counts[skill2]
        
        # Математична логіка Union
        union = count1 + count2 - intersection
        jaccard_score = (intersection / union) * 100
        
        jaccard_data.append([skill1, skill2, intersection, round(jaccard_score, 1)])

    df_results = pd.DataFrame(jaccard_data, columns=['Навичка_1', 'Навичка_2', 'Спільні_згадки', 'Jaccard_Score_%'])
    
    # сортування від найсильнішого відсоткового зв'язку до найслабшого
    df_results = df_results.sort_values(by=['Jaccard_Score_%', 'Спільні_згадки'], ascending=[False, False]).reset_index(drop=True)

    print("\n  МАТРИЦЯ КОРЕЛЯЦІЙ (ІНДЕКС ЖАККАРА)")
    print(df_results.head(15).to_string(index=False))
    print("\nМатематичну модель зв'язків успішно побудовано.")

if __name__ == '__main__':
    calculate_jaccard_index()