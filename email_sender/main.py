from graph import final_graph
from langgraph.types import Command

config = {
    'configurable' :
    {
        'thread_id': "001"
    }
}

query = "Write a mail to lexx luthor at lexxluthor1752@gmail.com for sick leave on 18 dec 2026"

res = final_graph.invoke({'user_request': query}, config)

while res.get("__interrupt__"):
    
    question = res["__interrupt__"][0].value
    print("AI:", question)
    ans = input("You: ")

    res = final_graph.invoke(Command(resume = ans), config)



# print(res)