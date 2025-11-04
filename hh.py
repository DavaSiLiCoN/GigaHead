import requests
import json
import re


MAIN_URL = "https://api.hh.ru"


def main():
    vacancies = get_vacancies()
    print(json.dumps(vacancies[1], indent=2, ensure_ascii=False))
    print("="*150)
    job_info = get_job_info(vacancies[5]["id"])
    print(json.dumps(job_info,indent=2,ensure_ascii=False))
    print(remove_html_tag(job_info["name"]))
    print(remove_html_tag(job_info["description"]))


def get_vacancies(text:str|None = None):
    url = MAIN_URL + "/vacancies?text=разработчик&area=1"
    responce = requests.get(url=url)
    data = responce.content.decode()
    responce.close()
    return json.loads(data)["items"]


def apply(cv_id:str,job_id:str,messaage:str):
    url = MAIN_URL + f"/negotiations"
    params = {
        "message":messaage,
        "resume_id":cv_id,
        "vacancy_id":job_id
    }
    return requests.post(url,data=params)


def get_job_info(id:str):
    url = MAIN_URL + f"/vacancies/{id}"
    responce = requests.get(url=url)
    data = responce.content.decode()
    responce.close()
    return json.loads(data)


def remove_html_tag(string:str) -> str:
    clean = re.compile('<.*?>')
    return re.sub(clean, '', string)


def get_cv():
    raise NotImplementedError

if __name__ == "__main__":
    main()
