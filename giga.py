from gigachat import GigaChat
from langchain_gigachat.chat_models import GigaChat
import json


def main():
    with open("credentials.json") as file:
        credentials = json.load(file)
    auth_key = credentials["auth_key"]
    print(credentials,auth_key)
    giga = GigaChat(
        credentials=auth_key,
        verify_ssl_certs=False,
        model="GigaChat"
        )
    print(giga.invoke("Hello, world!"))


if __name__ == "__main__":
    main()
