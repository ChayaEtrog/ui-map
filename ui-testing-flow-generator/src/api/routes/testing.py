from fastapi import APIRouter, HTTPException
from typing import List
from src.api.models.graph_models import GraphStep
from src.services.graph_builder import GraphBuilder

router = APIRouter()

@router.post("/generate-steps", response_model=List[GraphStep])
async def generate_test_steps(instructions: str):
    try:
        graph_builder = GraphBuilder()
        steps = graph_builder.generate_steps_from_instructions(instructions)
        return steps
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))