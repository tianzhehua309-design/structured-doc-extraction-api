# 用一个已经装好 Python 3.11 的轻量 Linux 环境作为基础。
FROM python:3.11-slim

# 进入容器后，项目放在 /app 目录里。
WORKDIR /app

# 把本机项目里的 requirements.txt 复制到容器的 /app 目录。
COPY requirements.txt .

# 在容器里安装 FastAPI、uvicorn、httpx 等依赖。
RUN python -m pip install --no-cache-dir -r requirements.txt

# 把当前项目所有文件复制进容器。
COPY . .

# 说明容器里的服务会监听 8000 端口。
EXPOSE 8000

#意思是容器启动后运行：uvicorn src.app.main:app --host 0.0.0.0 --port 8000
CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "8000"]