FROM python:3.13-slim

WORKDIR /app
COPY docs ./docs
COPY src ./src

# /health reports this value, so a running container shows its own release
ARG GIT_SHA=dev
ENV APP_VERSION=$GIT_SHA PYTHONUNBUFFERED=1

USER nobody
EXPOSE 8000
CMD ["python", "src/service.py"]
