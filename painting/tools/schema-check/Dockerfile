# Checks contract files against their schemas with check-jsonschema (python-jsonschema project).
# To upgrade, change the version.
FROM python:3.13-slim
RUN pip install --no-cache-dir check-jsonschema==0.40.0
ENTRYPOINT ["check-jsonschema"]
