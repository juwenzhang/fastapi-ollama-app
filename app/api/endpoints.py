from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from ..core.ollama_client import ollama_client
from ..models.schame import (
    ModelsResponse, 
    ChatRequest, 
    HealthCheck
)
import json

router = APIRouter()

@router.get("/health", response_model=HealthCheck)
async def health_check():
    try:
        model_list_with_config = await ollama_client.get_models()
        model_names = [model["name"] for model in model_list_with_config["modelConfigs"]]
        return HealthCheck(
            status="healthy",
            ollama_available=True,
            available_models=model_names
        )
    except Exception as e:
        return HealthCheck(
            status="unhealthy",
            ollama_available=False,
            available_models=[]
        )

@router.get("/models", response_model=ModelsResponse)
async def list_models():
    try:
        model_list_with_config = await ollama_client.get_models()
        return ModelsResponse(models=model_list_with_config["modelConfigs"])
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"无法获取模型列表: {str(e)}")

@router.post("/chat")
async def chat_stream(request: ChatRequest):
    async def generate():
        try:
            async for chunk in ollama_client.generate_stream(
                model=request.model,
                prompt=request.prompt,
                temperature=request.temperature,
                top_p=request.top_p,
                num_predict=request.max_length
            ):
                yield f"data: {json.dumps({'response': chunk, 'done': False})}\n\n"
            yield f"data: {json.dumps({'response': '', 'done': True})}\n\n"
        except Exception as e:
            error_data = json.dumps({"error": str(e), "done": True})
            yield f"data: {error_data}\n\n"
    return StreamingResponse(
        generate(),
        media_type="text/plain",
        headers={
            "Content-Type": "text/event-stream",  # SSE 明确指定吧
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
        }
    )
