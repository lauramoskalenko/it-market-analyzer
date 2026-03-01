from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import pandas as pd
from itertools import combinations
from collections import Counter
from functools import lru_cache 

app = FastAPI(title="IT Market Analyzer API")

# ЗАХИСТ ВІД БЛОКУВАННЯ БРАУЗЕРОМ (CORS Policy)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ЗАХИСТ ВІД ПЕРЕНАВАНТАЖЕННЯ
@lru_cache(maxsize=1)
def calculate_matrix():
    print("Виконання важких математичних обчислень...")
    with sqlite3.connect('market.db') as conn:
        query = '''
            SELECT v.id, t.name 
            FROM Vacancy v
            JOIN VacancySkill vs ON v.id = vs.vacancy_id
            JOIN Technology t ON vs.tech_id = t.id
        '''
        df_raw = pd.read_sql_query(query, conn)

    if df_raw.empty:
        return {"error": "База даних порожня."}

    skill_counts = df_raw['name'].value_counts().to_dict()
    vacancy_skills = df_raw.groupby('id')['name'].apply(lambda x: sorted(list(set(x)))).to_dict()

    pair_counts = Counter()
    for skills in vacancy_skills.values():
        if len(skills) > 1:
            pair_counts.update(combinations(skills, 2))

    jaccard_data = []
    for (skill1, skill2), intersection in pair_counts.items():
        union = skill_counts[skill1] + skill_counts[skill2] - intersection
        jaccard_score = round((intersection / union) * 100, 1)
        jaccard_data.append({
            "skill_1": skill1, "skill_2": skill2, 
            "shared_mentions": intersection, "jaccard_score": jaccard_score
        })

    jaccard_data.sort(key=lambda x: x["jaccard_score"], reverse=True)
    return {"data": jaccard_data[:15]}

@app.get("/")
def read_root():
    return {"status": "success", "message": "Бекенд-сервер IT Market Analyzer працює!"}

@app.get("/api/matrix")
def get_correlation_matrix():
    return calculate_matrix()

# Маршрут для примусового оновлення аналітики (якщо спарсили нові вакансії)
@app.post("/api/matrix/refresh")
def refresh_matrix():
    calculate_matrix.cache_clear()
    return {"status": "success", "message": "Кеш матриці успішно скинуто!"}