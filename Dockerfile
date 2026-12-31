FROM python:3.12-slim
WORKDIR /app
COPY router/ router/
COPY router_cli.py pyproject.toml README.md ./
RUN pip install --no-cache-dir .
ENTRYPOINT ["mcp-router"]
CMD ["--strategy", "lowest_cost"]
