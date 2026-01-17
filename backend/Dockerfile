FROM public.ecr.aws/lambda/python:3.12

# System deps for optional PDF (WeasyPrint) are heavy; we keep HTML default.
# If you need PDF server-side, consider a custom image with WeasyPrint deps.

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . ${LAMBDA_TASK_ROOT}
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# FastAPI entry for Lambda
CMD ["app.handler"]
