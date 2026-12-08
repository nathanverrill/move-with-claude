# Checks PAL documents against their schema with check-jsonschema (python-jsonschema project).
# To upgrade, change the version.
FROM python:3.13-slim
RUN pip install --no-cache-dir check-jsonschema==0.40.0
ENTRYPOINT ["check-jsonschema", "--schemafile", "/work/contracts/pal/pal-1.schema.json"]
