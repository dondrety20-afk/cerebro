from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from colibri.config import settings
from colibri.providers import build_provider
from colibri.service import ColibriService
from colibri.store import Store

store = Store(settings.db_path)
service = ColibriService(store, build_provider(settings), settings.max_context_chars)
app = FastAPI(title="Colibrì prototype", version="0.1.0",
              description="Local development prototype. Not production-secure.")


class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=20_000)
    memory_ids: list[str] = Field(default_factory=list)


class MemoryInput(BaseModel):
    content: str = Field(min_length=1, max_length=50_000)
    tags: list[str] = Field(default_factory=list)


class LifecycleInput(BaseModel):
    state: str


class ProposalInput(BaseModel):
    description: str = Field(min_length=1, max_length=2_000)
    action_type: str
    payload: dict


class ApprovalInput(BaseModel):
    token: str


class ResourceInput(BaseModel):
    direction: str
    units: float = Field(gt=0)
    reason: str = Field(min_length=1, max_length=500)


@app.get("/health")
def health():
    return {"ok": True, "lifecycle": store.identity()["lifecycle"], "provider": settings.provider}


@app.get("/identity")
def identity():
    return store.identity()


@app.post("/lifecycle")
def lifecycle(body: LifecycleInput):
    try:
        store.set_lifecycle(body.state)
        return store.identity()
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/chat")
async def chat(body: ChatInput):
    try:
        return {"response": await service.chat(body.message, body.memory_ids)}
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.post("/memories")
def add_memory(body: MemoryInput):
    return {"id": store.add_memory(body.content, body.tags)}


@app.get("/memories")
def list_memories():
    return store.memories()


@app.post("/actions/propose")
def propose(body: ProposalInput):
    try:
        return {"id": service.propose_action(body.description, body.action_type, body.payload),
                "status": "pending"}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/actions/{proposal_id}/approve")
def approve(proposal_id: str):
    try:
        return {"approval_token": store.approve(proposal_id)}
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc


@app.post("/actions/{proposal_id}/execute")
def execute(proposal_id: str, body: ApprovalInput):
    try:
        return service.execute_action(proposal_id, body.token)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(403, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/resources/entries")
def resource_entry(body: ResourceInput):
    try:
        return {"id": store.add_resource_entry(body.direction, body.units, body.reason),
                "balance": store.resource_balance()}
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.get("/resources/balance")
def resource_balance():
    return {"units": store.resource_balance(), "unit_name": "prototype-resource-unit"}


@app.get("/export")
def export_state():
    return store.export()
