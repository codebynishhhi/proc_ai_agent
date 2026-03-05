# Nodes - each node here is a function
graph.add_node("classifier",  intent_classifier)
graph.add_node("sql_agent",   sql_agent)
graph.add_node("doc_agent",   doc_agent)
graph.add_node("planner",     planner_agent)
graph.add_node("grader",      grader_agent)

# Edges - routing logic comes here 
graph.add_edge(START, "classifier")

graph.add_conditional_edges("classifier", route_by_intent, {
    "SQL_QUERY" : "sql_agent",
    "DOC_LOOKUP": "doc_agent",
    "COMPLEX": "planner_agent"
})

# each sql, doc and complex agent gives output to grader agent for validation

graph.add_edge("sql_agent", "grader_agent")
graph.add_edge("doc_agent", "grader_agent")
graph.add_edge("planner_agent", "grader_agent")

# Grader conditional edges - based on grader pass/fail
# if pass - end the process & give output to user
# if fail - send back the ques + intented agent output response + feedback

graph.add_conditional_edges("grader", route_by_grade, {
    "PASS": END,
    "FAIL", "retry_node"

})
