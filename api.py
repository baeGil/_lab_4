from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel
import json
import asyncio

# Import graph from agent
from agent import graph

app = FastAPI(title="Travel Agent")

# Allow CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default_thread"

@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """
    Endpoint SSE (Server-Sent Events) to stream trace data and final response
    in real-time to Frontend Vite.
    """
    config = {"configurable": {"thread_id": req.thread_id}}

    async def event_generator():
        # Yield the initial 'thinking' state
        yield {
            "event": "status",
            "data": json.dumps({"status": "thinking"})
        }

        try:
            # Run synchronously in a thread (because graph stream is a sync generator in current code)
            # However, to avoid blocking the asyncio loop, it is best to run in run_in_executor
            
            async for event in graph.astream({"messages": [("human", req.message)]}, config=config):
                for node, values in event.items():
                    latest_msg = values["messages"][-1]
                    
                    if node == "agent":
                        if latest_msg.tool_calls:
                            for tc in latest_msg.tool_calls:
                                trace_info = {
                                    "type": "tool_call",
                                    "node": "agent",
                                    "tool_name": tc["name"],
                                    "args": tc["args"]
                                }
                                yield {
                                    "event": "trace",
                                    "data": json.dumps(trace_info)
                                }
                        else:
                            content = latest_msg.content
                            yield {
                                "event": "message",
                                "data": json.dumps({"content": content})
                            }
                    elif node == "tools":
                        # May have multiple tool calls in the same step
                        trace_info = {
                            "type": "tool_result",
                            "node": "tools",
                            "tool_name": latest_msg.name,
                            "result": "Successfully retrieved system data" # Avoid printing the entire heavy json text causing lag
                        }
                        yield {
                            "event": "trace",
                            "data": json.dumps(trace_info)
                        }
                        
        except Exception as e:
            yield {
                "event": "error",
                "data": json.dumps({"error": str(e)})
            }
            
        # End stream
        yield {
            "event": "done",
            "data": json.dumps({"status": "completed"})
        }

    return EventSourceResponse(event_generator())

