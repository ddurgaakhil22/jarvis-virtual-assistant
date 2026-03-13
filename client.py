import os
from groq import Groq

# pip install groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

completion = client.chat.completions.create(
    model="mixtral-8x7b-32768",
    messages=[
        {"role": "system", "content": "You are a virtual assistant named Jarvis."},
        {"role": "user", "content": "what is coding"}
    ]
)

print(completion.choices[0].message.content)