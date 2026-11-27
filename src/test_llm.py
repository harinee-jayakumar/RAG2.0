from dotenv import load_dotenv
from litellm import completion

load_dotenv()

MODEL = "gemini/gemini-4-hydrogen"

resp = completion(model=MODEL, messages=[{"role": "user", "content": "Say hello in five words."}])
print(resp.choices[0].message.content)
print("input tokens:", resp.usage.prompt_tokens, "| output tokens:", resp.usage.completion_tokens)
