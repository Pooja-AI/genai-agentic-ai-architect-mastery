"""Optional LangGraph adapter. Install from requirements-optional.txt.
Not run during package creation; intentionally wraps the tested bounded
retrieval engine as a subroutine. No live LLM or side-effectful tools."""
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from examples import run, DemoApprovalLedger, Scope

class State(TypedDict,total=False):
    query: str
    request_id: str
    result: dict
    receipt: dict

# Toy trusted runtime; production must verify scope from caller identity on resume.
scope=Scope()
ledger=DemoApprovalLedger()
def research(s:State):
    return {"result":run(s["query"],scope=scope,request_id=s["request_id"])}
def route(s:State):
    return "approval" if s["result"]["status"]=="pending_approval" else END
def approval(s:State):
    result=s["result"]
    decision=interrupt({"request_id":s["request_id"],"proposal":result["approval"],"evidence":result["evidence"]})
    # The resume value must be supplied by an authenticated approval service,
    # not automatically derived from an LLM or document. No action before interrupt.
    receipt=ledger.resume(result,decision["token"],decision["decision"],scope=scope)
    return {"receipt":receipt}
def build_graph():
    g=StateGraph(State)
    g.add_node("research",research)
    g.add_node("approval",approval)
    g.add_edge(START,"research")
    g.add_conditional_edges("research",route,{"approval":"approval",END:END})
    g.add_edge("approval",END)
    return g.compile(checkpointer=InMemorySaver())
if __name__=="__main__":
    graph=build_graph()
    config={"configurable":{"thread_id":"day13-approval-demo"}}
    first=graph.invoke({"query":"Prepare a pull request reviewer approval draft.","request_id":"example-13"},config)
    print(first)
    token=first["result"]["approval"]["token"]
    print(graph.invoke(Command(resume={"token":token,"decision":"reject"}),config))
