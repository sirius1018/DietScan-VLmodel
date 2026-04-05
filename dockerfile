# 採用 3.12 輕量化底層
FROM python:3.12-slim-bookworm

# 注入 uv 執行檔
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 設定環境變數
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# 建立非特權使用者
RUN useradd -m -U appuser
WORKDIR /app

# 第一階段：只複製相依性定義檔，利用快取極速安裝
# (如果你還沒有生成 uv.lock，請先在開發環境執行 uv lock)
COPY pyproject.toml uv.lock ./

# 🚀 關鍵修正：只透過 uv sync 安裝依賴到預設的 /app/.venv，完全不嘗試安裝專案本身
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# 第二階段：複製應用程式程式碼
COPY . .

# 修改權限並切換使用者
RUN chown -R appuser:appuser /app
USER appuser

# 設定 PATH，讓容器預設使用 .venv 內的執行檔
ENV PATH="/app/.venv/bin:$PATH"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]