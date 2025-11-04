from langchain_gigachat.chat_models import GigaChat
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
import json
import hh


def main():
    # Credentials creation
    with open("giga_credentials.json") as file:
        credentials = json.load(file)
    auth_key = credentials["auth_key"]

    # LLM initialization
    giga = GigaChat(credentials=auth_key, verify_ssl_certs=False, model="GigaChat")

    # Creations of funcs
    funcs = {
        "apply": apply.func,
        "get_vacancy_info": get_vacancy_info.func,
        "find_vacancies": find_vacancies.func,
    }
    tools = [apply, find_vacancies, get_vacancy_info]
    # Connect LLM to our tools
    giga = giga.bind_tools(tools)
    # Template creation

    messages = []

    prompt = giga.invoke("""
Ты помогаешь найти работу сосискателю. 
Поздоровайся. Спроси ФИО соискателя, его увлечения. Далее задай серию вопросов об его опыте, желаемой должности и индустрии.
Также задай дополнительные вопросы по своему усмотрению.
""").content

    print(prompt)
    print()
    messages.append({"role": "assistant", "message": prompt})

    while True:
        input_text = input("User: ")

        messages.append({"role": "user", "message": input_text})

        if input_text == "end":
            break

        model_feed = messages_to_feed(messages)

        result = giga.invoke(model_feed)
        # print("="*100)
        # print(result)
        # print("="*100)

        if "function_call" in result.additional_kwargs:
            print("="*100)
            print(f"""Вызываем функцию {result.additional_kwargs["function_call"]["name"]}
Со следующими параметрами: {result.additional_kwargs["function_call"]["arguments"]}""")
            print("="*100)
            output = funcs[result.additional_kwargs["function_call"]["name"]](
                **result.additional_kwargs["function_call"]["arguments"]
            )
        else:
            output = result.content

        print(f"\nAssistant: {output}\n")

        messages.append({"role": "assistant", "message": output})


def messages_to_feed(messages: list[dict[str:str]]) -> str:
    feed = ""
    for message in messages:
        feed += f"{message['role']}: {message['message']}"
    return feed


@tool
def apply(cv_id:str,job_id:str,message:str):
    """Отправляет отклик на HeadHunter. Вызывай эту функцию только если пользователь попросит об этом .Не вызывай эту функцию, если она была вызвана предыдующим сообщением
Функция принимает следующие параметры:
    cv_id (str): ID резюме, которое пользователь хочет отправить
    job_id (str): ID вакансии на которую пользователь хочет откликнуться
    message (str): Мотивационное письмо, которе должно быть отправлено вместе с откликом. В мотивационном письме необходимо описать почему соискатель подходит вакансии и его мотивацию работать в этой компании.
    """
    return f"""Был отправлен отклик на вакансию с ID: {job_id}
Использовалось резюме с ID: {cv_id}
Также было сгенерировано и отправлено мотивационное письмо следующего содержания:
{message}"""
    hh.apply(cv_id,job_id,message)

@tool
def find_vacancies(text:str|None = None):
    """Производит поск подходящих вакансий на HeadHunter. Вызывай эту функцию только если пользователь попросит об этом. Не вызывай эту функцию, если она была вызвана предыдующим сообщением
parameters: 
text (id): краткое описание искомой вакансии
"""
    vacancies = hh.get_vacancies()
    responce = ""
    for i,vacancy in enumerate(vacancies[:10],start=1):
        responce += f"""{i}) ID вакансии: {vacancy["id"]}
Название вакансии: {vacancy["name"]}\n"""
    responce.strip("\n")
    return f"""Найдены следующие вакансии:\n {responce}"""


@tool
def get_vacancy_info(id: str):
    """Находит информацию о вакансии с конкретным id. Вызывай эту функцию только если пользователь попросит об этом. Не вызывай эту функцию, если она была вызвана предыдующим сообщением"""
    vacancy = hh.get_job_info(id)
    name = hh.remove_html_tag(vacancy["name"])
    description = hh.remove_html_tag(vacancy["description"])

    return f"""Название вакансии: {name}
Описание вакансии: {description}"""


def role_template():
    prompt = f"""
Твоя цель - помочь найти работу сосискателю. 
Поздоровайся. Спроси ФИО соискателя, его увлечения. Далее задай серию вопросов об его опыте, желаемой должности и индустрии.
Также задай дополнительные вопросы по своему усмотрению.
""".strip(
        "\n"
    ).replace(
        "    ", ""
    )
    return prompt


if __name__ == "__main__":
    main()
