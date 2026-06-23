# 项目结构重构设计：归档至 proofread_assistant 文件夹

## 1. 背景与目标
为了使项目根目录结构更加整洁，需要将当前项目的所有核心源码、测试用例和文档文件移动到新建的子目录 `proofread_assistant` 中。
同时，必须在最外层根目录下保留虚拟环境 `.venv` 以及相关的全局配置文件（如 `pyproject.toml`、`uv.lock`、`.env.example`），以便用户无需进入子目录便能在根目录下直接调用 CLI 工具和运行测试。

## 2. 变更详情

### 2.1 目录结构重构
在当前项目根目录下创建新目录 `proofread_assistant`，并将以下内容进行移动：
* `proofread/` (项目核心源码包) -> `proofread_assistant/proofread/`
* `tests/` (项目测试目录) -> `proofread_assistant/tests/`
* `docs/` (项目现存文档) -> `proofread_assistant/docs/`
* `README.md` (项目自述文件) -> `proofread_assistant/README.md`

最外层将继续保留：
* `.agents/` (Superpowers 技能及配置)
* `.venv/` (Python 虚拟环境)
* `.pytest_cache/` (Pytest 运行缓存)
* `pyproject.toml` (项目配置)
* `uv.lock` (包依赖锁文件)
* `.env.example` & `.env` (环境变量配置)

### 2.2 配置文件更新
为了使 `uv` 和 `setuptools` 能够正确找到已被移动的 `proofread` 源码包，必须对外层的 `pyproject.toml` 文件进行配置修改。

修改 `pyproject.toml`，追加或修改以下内容：
```toml
[build-system]
requires = ["setuptools>=61.0.0"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["proofread_assistant"]
```

## 3. 验证方案

### 3.1 环境重新安装
在项目根目录下执行以下命令，清除旧的可编辑安装包并重新配置：
```bash
uv pip install -e .
```

### 3.2 运行自动化测试
运行 Pytest 以确保整个项目的模块导入与测试发现机制依然完全正常：
```bash
uv run pytest proofread_assistant/tests/ -v
```
测试通过标准：所有的 30 个单元测试和集成测试必须全部为 `PASSED` 状态。
