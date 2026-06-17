# Creating a chat bot
from langchain_mistralai import ChatMistralAI
from langchain_core.messages import AIMessage , SystemMessage , HumanMessage
from dotenv import load_dotenv
load_dotenv()

llm = ChatMistralAI(
    model = "mistral-small-latest"
)

print("---------------- Type 0 to exit ---------------")

choice = int(input("Tell your response : "))
if choice == 1:
    mode = "Your are angry Ai Agent.You respond aggressively and impatiently"
elif choice == 2:
    mode = "Your are Funny Ai Agent.You respond with humour"
elif choice == 3:
    mode = "Your are sad Ai Agent.You respond sadly."

messages = [
    SystemMessage(content = mode)
]

while True:
    prompt = input("You : ")
    if prompt == "0":
        break
    messages.append(HumanMessage(content = prompt))
    response = llm.invoke(messages)
    messages.append(AIMessage(content = response.content))
    print("Bot : " , response.content)