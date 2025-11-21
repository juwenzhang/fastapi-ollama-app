import httpx
import json
from typing import AsyncGenerator, Dict, Any, List
from .config import settings

"""
ollama 本地有提供一些 api 接口的，直接调度也是可以的，此时就不用去进行使用 `pip install ollama`

http://localhost:11434/api/tags 获取得到对应的 ollama list
http://localhost:11434/api/pull 直接进行的是对应的 ollama pull
http://localhost:11434/api/delete 进行的是调度 ollama delete 
http://localhost:11434/api/generate 进行模型的生成吧 
http://localhost:11434/api/chat 支持多轮对话
"""

"""
这里为什么自定义我们的 ollama_client 讷？
可能需要对比一下：因为使用我们的 nodejs 进行使用官方提供的 ollama 库的时候，相应是真的慢，真的是慢死了
然后的这里正好 python 的第三方库以及网络请求的 http client 库也是多的起飞，httpx requests 等
测试的时候正好相应的的确确快了很多以及对应的稳定性也好了很多，也有可能是 nodejs 启动的调试工具是 ts-node 的原因把 后续进行分析即可把
"""

class OllamaClient:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.timeout = settings.OLLAMA_TIMEOUT
        self.modelList: List[str] = []

    async def get_models(self) -> Dict[str, any]:
        """
        实现获取得到本地模型列表吧
        # 本地测试的数据是这样的讷
        # ollama 模型部署后的形式：http://localhost:11434/api/tags
        {
            "models": [
                {
                    "name": "qwen2.5:7b",
                    "model": "qwen2.5:7b",
                    "modified_at": "2025-11-20T10:06:48.025698509Z",
                    "size": 4683087332,
                    "digest": "845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e",
                    "details": {
                        "parent_model": "",
                        "format": "gguf",
                        "family": "qwen2",
                        "families": [
                        "qwen2"
                        ],
                        "parameter_size": "7.6B",
                        "quantization_level": "Q4_K_M"
                    }
                },
                {
                    "name": "gemma3:latest",
                    "model": "gemma3:latest",
                    "modified_at": "2025-11-20T09:02:40.607734156Z",
                    "size": 3338801804,
                    "digest": "a2af6cc3eb7fa8be8504abaf9b04e88f17a119ec3f04a3addf55f92841195f5a",
                    "details": {
                        "parent_model": "",
                        "format": "gguf",
                        "family": "gemma3",
                        "families": [
                        "gemma3"
                        ],
                        "parameter_size": "4.3B",
                        "quantization_level": "Q4_K_M"
                    }
                }
            ]
        }
        """
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                res = await client.get(f"{self.base_url}/api/tags")
                res.raise_for_status()
                data = res.json()
                modelConfigs = data.get("models", [])
                length = len(modelConfigs)
                if length == 0:
                    return []
                else:
                    for modelConfig in modelConfigs:
                        self.modelList.append(modelConfig["name"])
                return {
                    "modelConfigs": modelConfigs,
                    "modelList": self.modelList
                }
            except httpx.RequestError as e:
                raise Exception(e)

    async def generate_stream(
        self,
        model: str,
        prompt: str,
        **options
    ):
        # 这里进行调试的时候先进行注释一下把，因为的理解是：业务逻辑是先进行获取大模型列表在前端或者其他客户端进行渲染，然后进行调用其他的接口的讷
        # 但是客户端也是基于我们的模型列表进行渲染的，那么这个也可以不存在，哈哈
        # if len(self.modelList) == 0:
        #     yield "本地没有模型可以被调度"
        #     return
        # if model not in self.modelList:
        #     yield "用户选择的模型本地是不存在，请确认后再来吧"
        #     return
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": options
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json=payload
            ) as response:
                async for line in response.aiter_lines():
                    if line.strip():
                        try:
                            data = json.loads(line)
                            if "response" in data:
                                yield data["response"]
                            if data.get("done", False):
                                break
                        except json.JSONDecodeError:
                            continue

ollama_client = OllamaClient()
