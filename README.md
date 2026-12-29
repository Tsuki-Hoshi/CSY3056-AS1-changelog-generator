# Release Planner

CSY3056 Development Operations and Software Testing, Assignment 1 (AS1)<br>
By Junyo Ishizaka Antarasen (24801047)

A command-line tool that reads Git commits, works out the next version number and writes the release notes. Commits need to follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) format.

## Setup

Needs Python 3.15 and Git (Windows commands).

```
git clone https://github.com/Tsuki-Hoshi/CSY3056-AS1-changelog-generator.git
cd CSY3056-AS1-changelog-generator
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Run

```
.venv\Scripts\python -m src
```

- `--repo PATH` reads another repository
- `--notes` prints the release notes
- `--strict` stops if a commit is in the wrong format

## Test

```
.venv\Scripts\python -m pytest --cov=src --cov-branch
```

## Docker (PowerShell)

```
docker build -t release-planner:dev .
docker run --rm -v "${PWD}:/repo" release-planner:dev
```

## Pipeline

Jenkins runs the `Jenkinsfile` on every branch:

Setup > Test > Coverage Gate > Security Scan > Plan Release > Package > Build Image > Archive

If a stage fails, the rest are skipped.
