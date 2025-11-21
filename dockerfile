FROM python:3.11-slim

WORKDIR /app
RUN pip install uv
COPY pyproject.toml uv.lock ./
COPY . .

RUN uv sync --frozen

EXPOSE 8000

CMD ["uv", "run", "python", "-m", "app.main"]