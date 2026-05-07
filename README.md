# MiMo Agent Kit

[English](#english) | [中文](#中文)

---

## English

An extensible AI Agent framework powered by **Xiaomi MiMo API**. Build intelligent agents with multi-agent collaboration, tool calling, memory management, and workflow orchestration.

### Features

- **ReAct Agent** — Reasoning + Acting paradigm with automatic tool invocation
- **Planner Agent** — Task decomposition for complex goals
- **Executor Agent** — Parallel subtask execution with dependency resolution
- **Tool System** — Plugin-based architecture with auto-schema generation
- **Memory System** — Buffer, summary, and vector-based semantic retrieval
- **Orchestration** — Pipeline, parallel runner, and DAG workflow graph
- **CLI Interface** — Rich terminal UI with interactive chat
- **Async First** — Built on httpx for high-performance async operations

### Quick Start

```bash
# Install
pip install -e .

# Configure
cp .env.example .env
# Edit .env and set your MIMO_API_KEY

# Run CLI
mimo-agent

# Or run examples
python examples/simple_chat.py
python examples/tool_use.py
python examples/multi_agent.py
python examples/workflow.py
```

### Architecture

```
mimo_agent/
├── client.py          # Async MiMo API client (streaming, retry, usage tracking)
├── config.py          # Configuration management (env vars, .env file)
├── models.py          # Pydantic data models
├── agent/
│   ├── base.py        # BaseAgent with Think-Act-Observe loop
│   ├── react.py       # ReAct reasoning agent
│   ├── planner.py     # Task decomposition agent
│   └── executor.py    # Parallel task executor
├── tools/
│   ├── base.py        # BaseTool with auto-schema generation
│   ├── registry.py    # Tool registry with decorator registration
│   ├── web_search.py  # Web search (pluggable)
│   ├── code_executor.py # Sandboxed Python execution
│   ├── file_ops.py    # File read/write/list operations
│   └── calculator.py  # Safe math expression evaluator
├── memory/
│   ├── base.py        # BaseMemory interface
│   ├── buffer.py      # Sliding window buffer
│   ├── summary.py     # Auto-summarizing memory
│   └── vector.py      # TF-IDF semantic retrieval
├── orchestration/
│   ├── pipeline.py    # Sequential task pipeline
│   ├── parallel.py    # Parallel task runner
│   └── graph.py       # DAG workflow with conditional branching
└── cli/
    └── main.py        # Interactive Rich CLI
```

### Usage Example

```python
import asyncio
from mimo_agent import MiMoClient, ReActAgent

async def main():
    async with MiMoClient() as client:
        agent = ReActAgent(client=client)
        result = await agent.run("Calculate the factorial of 10")
        print(result.output)

asyncio.run(main())
```

### Custom Tools

```python
from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import tool

@tool
class MyTool(BaseTool):
    name = "my_tool"
    description = "Does something useful"

    async def run(self, input: str) -> str:
        return f"Processed: {input}"
```

### API Reference

| Class | Description |
|-------|-------------|
| `MiMoClient` | Async API client with streaming, retry, usage tracking |
| `ReActAgent` | Reasoning + Acting agent with tool calling |
| `PlannerAgent` | Decomposes complex tasks into subtasks |
| `ExecutorAgent` | Runs subtasks in parallel with dependency resolution |
| `BufferMemory` | Fixed-size sliding window memory |
| `SummaryMemory` | Auto-compressing memory with summaries |
| `VectorMemory` | Semantic retrieval with TF-IDF similarity |
| `Pipeline` | Sequential task chain |
| `ParallelRunner` | Parallel task execution |
| `WorkflowGraph` | DAG workflow with conditional branching |

---

## 中文

基于**小米 MiMo API** 的可扩展 AI Agent 框架。支持多 Agent 协作、工具调用、记忆管理和工作流编排。

### 核心特性

- **ReAct Agent** — 推理+行动范式，自动调用工具
- **Planner Agent** — 复杂任务拆解
- **Executor Agent** — 并行子任务执行，支持依赖解析
- **工具系统** — 插件式架构，自动生成参数 Schema
- **记忆系统** — 缓冲区、摘要、向量语义检索三种模式
- **编排系统** — 串行流水线、并行执行器、DAG 工作流图
- **CLI 界面** — 基于 Rich 的终端交互式聊天
- **异步优先** — 基于 httpx 的高性能异步操作

### 快速开始

```bash
# 安装
pip install -e .

# 配置
cp .env.example .env
# 编辑 .env 设置 MIMO_API_KEY

# 启动 CLI
mimo-agent

# 运行示例
python examples/simple_chat.py
python examples/tool_use.py
python examples/multi_agent.py
python examples/workflow.py
```

### 项目架构

```
mimo_agent/
├── client.py          # 异步 MiMo API 客户端（流式、重试、用量统计）
├── config.py          # 配置管理（环境变量、.env 文件）
├── models.py          # Pydantic 数据模型
├── agent/
│   ├── base.py        # BaseAgent 基类（思考-行动-观察循环）
│   ├── react.py       # ReAct 推理 Agent
│   ├── planner.py     # 任务拆解 Agent
│   └── executor.py    # 并行任务执行器
├── tools/
│   ├── base.py        # BaseTool 基类（自动生成 Schema）
│   ├── registry.py    # 工具注册表（装饰器注册）
│   ├── web_search.py  # 网络搜索（可插拔）
│   ├── code_executor.py # 沙箱化 Python 执行
│   ├── file_ops.py    # 文件读写操作
│   └── calculator.py  # 安全数学表达式求值
├── memory/
│   ├── base.py        # BaseMemory 接口
│   ├── buffer.py      # 滑动窗口缓冲区
│   ├── summary.py     # 自动摘要压缩记忆
│   └── vector.py      # TF-IDF 语义检索
├── orchestration/
│   ├── pipeline.py    # 串行任务流水线
│   ├── parallel.py    # 并行任务执行器
│   └── graph.py       # DAG 工作流（条件分支）
└── cli/
    └── main.py        # 交互式 Rich CLI
```

### 使用示例

```python
import asyncio
from mimo_agent import MiMoClient, ReActAgent

async def main():
    async with MiMoClient() as client:
        agent = ReActAgent(client=client)
        result = await agent.run("计算 10 的阶乘")
        print(result.output)

asyncio.run(main())
```

### 自定义工具

```python
from mimo_agent.tools.base import BaseTool
from mimo_agent.tools.registry import tool

@tool
class MyTool(BaseTool):
    name = "my_tool"
    description = "做一些有用的事情"

    async def run(self, input: str) -> str:
        return f"处理结果: {input}"
```

### License

MIT
