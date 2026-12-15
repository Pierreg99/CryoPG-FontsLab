FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml fontslab.py fontslab_sdk.py fontslab_security.py fontslab_generator.py /app/
COPY requirements/runtime-linux-py312.lock /app/runtime.lock
COPY requirements/build-linux-py312.lock /app/build.lock
COPY security/parser_worker.py security/coverage_fuzz.py /app/
RUN pip install --no-cache-dir --only-binary=:all: --require-hashes -r /app/build.lock && pip install --no-cache-dir --only-binary=:all: --require-hashes -r /app/runtime.lock && pip install --no-cache-dir --no-index --no-deps --no-build-isolation . && pip check
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 65534:65534
ENTRYPOINT ["python","/app/parser_worker.py"]
