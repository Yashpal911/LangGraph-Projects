from langgraph.graph import StateGraph, START, END
from state import EmailState
from langgraph.checkpoint.memory import InMemorySaver

from nodes import (
    analyze_request,
    ask_question,
    draft_email,
    approval,
    feedback,
    redraft_email,
    email_sent,
    approval_route,
    question_route
)

graph = StateGraph(EmailState)

graph.add_node('analyze', analyze_request)
graph.add_node('question', ask_question)
graph.add_node('draft', draft_email)
graph.add_node('approval', approval)
graph.add_node('feedback', feedback)
graph.add_node('redraft', redraft_email)
graph.add_node('sent', email_sent)


graph.add_edge(START, 'analyze')
graph.add_conditional_edges('analyze', question_route, {
    True : 'draft',
    False : 'question'
})
graph.add_edge('question', 'analyze')
graph.add_edge('draft', 'approval')
graph.add_conditional_edges('approval', approval_route, {
    True : 'sent',
    False : 'feedback',
    'else' : 'approval'
})
graph.add_edge('feedback', 'redraft')
graph.add_edge('redraft', 'approval')
graph.add_edge('sent', END)

final_graph = graph.compile(checkpointer=InMemorySaver())
