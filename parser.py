import sqlite3
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import random

def run_deep_parser():
    categories = ["Python", "Front End", "Java", "Node.js", "QA", "DevOps", "C++", "Golang"]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    conn = sqlite3.connect('market.db')
    cursor = conn.cursor()
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    total_new = 0
    total_dupes = 0

    print("ЗАПУСК ENTERPRISE ПАРСЕРА (ГОРИЗОНТАЛЬНЕ СКАНУВАННЯ)")

    for category in categories:
        print(f"\n[>] Сканування категорії: {category}...")
        
        url_category = category.replace(" ", "%20")
        url = f"https://jobs.dou.ua/vacancies/?category={url_category}"
        
        try:
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"Помилка доступу до {category}")
                continue

            soup = BeautifulSoup(response.content, 'html.parser')
            vacancies = soup.find_all('a', class_='vt')
            
            new_records = 0
            duplicates = 0
            
            for vac in vacancies:
                title = vac.text.strip()
                link = vac.get('href')
                
                company_tag = vac.find_next('a', class_='company')
                company_name = company_tag.text.strip() if company_tag else "Не вказано"
                
                try:
                    detail_resp = requests.get(link, headers=headers)
                    detail_soup = BeautifulSoup(detail_resp.content, 'html.parser')
                    description_block = detail_soup.find('div', class_='b-typo')
                    full_text = description_block.text.strip() if description_block else "Текст не знайдено"
                except Exception as e:
                    full_text = f"Помилка завантаження: {e}"

                cursor.execute('''
                    INSERT OR IGNORE INTO Vacancy (title, company, url, grade, salary_min, salary_max, parsed_date, raw_text)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (title, company_name, link, 'Не визначено', 0, 0, current_date, full_text))
                
                if cursor.rowcount > 0:
                    new_records += 1
                else:
                    duplicates += 1
                
                # Анти-DDOS: плаваюча затримка від 1.0 до 2.5 секунд
                time.sleep(random.uniform(1.0, 2.5))
            
            print(f"[-] Результат по {category}: Нових {new_records}, Дублікатів {duplicates}")
            total_new += new_records
            total_dupes += duplicates
            
        except Exception as e:
             print(f"Критична помилка в категорії {category}: {e}")
             
    conn.commit()
    conn.close()
    print(f"\n=== АУДИТ РИНКУ ЗАВЕРШЕНО ===")
    print(f"Загалом додано нових вакансій: {total_new}. Пропущено: {total_dupes}.")

if __name__ == '__main__':
    run_deep_parser()