* 本地调试运行的时候 `uv tree`
* 查看可以切换的 python 版本 `uv python list`
* 切换到稳定的版本吧 `uv python install 3.11.14`
* 当前项目使用 `uv python pin 3.11.14`
* `https://www.python.org/downloads/windows/`
* `uv run python -m app.main`


```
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
测试的时候正好相应的的确确快了很多以及对应的稳定性也好了很多，也有可能是 nodejs 启动的调试工具是 ts-node 的原因把 后续进行对比分析一下吧
"""
```