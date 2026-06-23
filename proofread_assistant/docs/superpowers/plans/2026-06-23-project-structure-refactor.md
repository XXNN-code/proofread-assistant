# Project Structure Refactor Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Move project source code, tests, and documentation into a new `proofread_assistant` folder, keeping configuration files and virtual environment at the root level, and update configuration so everything runs seamlessly.

**Architecture:** Create a new subfolder `proofread_assistant`, move core components inside, update setuptools find-packages settings in root `pyproject.toml`, and run development mode install via `uv`.

**Tech Stack:** Python 3.10+, uv, setuptools

## Global Constraints
- Target Python source version: >=3.10
- Root virtual environment location: `.venv/`
- Target folder name: `proofread_assistant`

---

### Task 1: Directory Restructuring

**Files:**
- Create: `proofread_assistant/`
- Modify: Move `proofread/`, `tests/`, `docs/`, `README.md` to `proofread_assistant/`

**Interfaces:**
- Consumes: Existing files at root level
- Produces: Relocated file tree under `proofread_assistant/`

- [ ] **Step 1: Create the proofread_assistant directory**
  
  Run PowerShell command to create the folder if it doesn't exist:
  `New-Item -ItemType Directory -Force -Path proofread_assistant`

- [ ] **Step 2: Move the directories and README**
  
  Run PowerShell commands to move folders:
  ```powershell
  Move-Item -Path proofread -Destination proofread_assistant\proofread -Force
  Move-Item -Path tests -Destination proofread_assistant\tests -Force
  Move-Item -Path docs -Destination proofread_assistant\docs -Force
  Move-Item -Path README.md -Destination proofread_assistant\README.md -Force
  ```

- [ ] **Step 3: Verify the directory structure**
  
  Verify using `Get-ChildItem proofread_assistant` that all components are inside.
  Expected folders: `proofread`, `tests`, `docs`
  Expected files: `README.md`

- [ ] **Step 4: Commit the moved files**
  
  Check git status and commit (if git repository is initialized):
  ```bash
  git add proofread_assistant
  git add -u
  git commit -m "refactor: move source, tests and docs to proofread_assistant"
  ```

---

### Task 2: Config Update & Package Registration

**Files:**
- Modify: `pyproject.toml`

**Interfaces:**
- Consumes: Relocated `proofread` directory structure
- Produces: Correct setuptools mapping to build wheel from `proofread_assistant`

- [ ] **Step 1: Update pyproject.toml package find configuration**

  Open `pyproject.toml` and change it to look exactly like this:
  ```toml
  [project]
  name = "proofread"
  version = "0.1.0"
  description = "语音转文字校对工具 - 通过 LLM 自动校对语音识别文本"
  requires-python = ">=3.10"
  dependencies = [
      "openai>=1.0",
      "python-dotenv>=1.0",
  ]

  [project.optional-dependencies]
  dev = ["pytest>=8.0"]

  [project.scripts]
  proofread = "proofread.cli:main"

  [build-system]
  requires = ["setuptools>=61.0.0"]
  build-backend = "setuptools.build_meta"

  [tool.setuptools.packages.find]
  where = ["proofread_assistant"]
  ```

- [ ] **Step 2: Re-run editable installation**
  
  Run command:
  `uv pip install -e .`
  Expected output: Success output showing `proofread` version 0.1.0 installed from `file:///C:/Users/Xiang/Downloads/VibeCoding` or similar.

- [ ] **Step 3: Commit pyproject.toml changes**
  
  Run:
  ```bash
  git add pyproject.toml
  git commit -m "config: update packages lookup directory in pyproject.toml"
  ```

---

### Task 3: Complete Testing & Integration Verification

**Files:**
- Test: `proofread_assistant/tests/`

**Interfaces:**
- Consumes: Configured editable installation in `.venv`
- Produces: Test verification logs showing 30 successful test outcomes

- [ ] **Step 1: Execute all pytest tests**
  
  Run pytest referencing the new location of test files:
  `uv run pytest proofread_assistant/tests/ -v`
  
  Expected output:
  `============================== 30 passed in ...s ===============================`

- [ ] **Step 2: Test the CLI run execution**
  
  Test by calling the cli entry point module to ensure imports resolves correctly:
  `uv run python -m proofread --help`
  
  Expected output: Show usage helper output for the proofread tool.
