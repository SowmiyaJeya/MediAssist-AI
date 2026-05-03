from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from agent import run_agent
import asyncio

app = FastAPI()

@app.post("/ask")
async def ask(request: Request):
    body = await request.json()
    question = body.get("question")

    print("Incoming:", question)   # moved before return

    if not question:
        return JSONResponse(status_code=400, content={"error": "question is required"})

    try:
        # Run sync agent in a thread pool so it doesn't block the event loop
        result = await asyncio.get_event_loop().run_in_executor(
            None, run_agent, question
        )
        return {"response": result}

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})