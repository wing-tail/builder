FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates git jq python3 python3-venv shellcheck \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /opt/test \
    && /opt/test/bin/pip install --no-cache-dir ansible ansible-lint pytest pytest-cov

ENV PATH=/opt/test/bin:$PATH

RUN useradd --create-home tester
WORKDIR /workspace
RUN chown tester /workspace
COPY --chown=tester . .
USER tester

CMD ["bash", "tests/run.sh"]
