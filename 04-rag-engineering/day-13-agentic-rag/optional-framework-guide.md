# Optional LangGraph and real-world adaptation
The core code is executable without frameworks. `optional_langgraph.py` wraps
the tested research loop in a graph and pauses for approval via interrupt.
Install separately (`python -m pip install -r requirements-optional.txt`).
It illustrates START, END, StateGraph, conditional edges, checkpointer,
thread_id, interrupt and Command(resume=...). Not run in creation environment.
A node interrupted before completion can be re-executed on resume; put
side effects behind approval and durable idempotency. InMemorySaver and the
demo ledger disappear on process exit; replace both with appropriate durable
storage and authorization. Derive scope from verified identity, not thread ID.
A digest is binding, not a signed approval or security credential.

In a larger graph split plan, retrieve, evaluate, rewrite, synthesize and
approval into individual nodes with serialized state. Supply trusted runtime
dependencies separately. Avoid unconstrained LLM tool loops. Verify package docs
and pin tested versions before integration.
