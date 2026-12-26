FROM python:3.15.3-slim

# The tool reads tags and commits with the git command.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home planner
WORKDIR /app
COPY src/ ./src/

# Run as a normal user rather than root, so the container has fewer rights.
USER planner

# The mounted repo belongs to a different user, which git refuses to read
# unless the folder is marked as safe.
RUN git config --global --add safe.directory /repo

ENTRYPOINT ["python", "-m", "src"]
CMD ["--repo", "/repo"]