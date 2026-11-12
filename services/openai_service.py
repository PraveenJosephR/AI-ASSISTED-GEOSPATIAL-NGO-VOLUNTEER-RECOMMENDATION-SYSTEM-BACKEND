from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq()


def test_groq():
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant."
            },
            {
                "role": "user",
                "content": "Explain AHP and TOPSIS in two sentences."
            }
        ]
    )

    print(response.choices[0].message.content)


if __name__ == "__main__":
    test_groq()