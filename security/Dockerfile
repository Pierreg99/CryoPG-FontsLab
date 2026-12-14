FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml fontslab.py fontslab_sdk.py fontslab_security.py fontslab_generator.py /app/
RUN pip install --no-cache-dir .
USER 65534:65534
ENTRYPOINT ["python","-m","fontslab_sdk","metadata"]
