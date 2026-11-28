from dotenv import load_dotenv

load_dotenv()

from pydantic import BaseModel
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from typing import Annotated


class ChatState(BaseModel):
    messages: Annotated[list, add_messages]


llm = ChatGroq(model="openai/gpt-oss-20b")


def chatBotNode(state: ChatState) -> ChatState:
    res = llm.invoke(state.messages)
    state.messages = [res]
    return state


memory = InMemorySaver()

graph = StateGraph(ChatState)
graph.add_node("chatBot", chatBotNode)

graph.add_edge(START, "chatBot")
graph.add_edge("chatBot", END)

graph = graph.compile(checkpointer=memory)

from IPython.display import Image

Image(graph.get_graph().draw_mermaid_png())

config = {"configurable": {"thread_id": "my_bot_1"}}

while True:
    user = input("User: ")
    if user.lower() == "quit":
        print("Exiting the chat. Goodbye!")
        break
    
    res = graph.invoke({"messages": [{"role": "user", "content": user}]}, config)

    ans = res["messages"][-1].content
    print("AI: ", ans)
