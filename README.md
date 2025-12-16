# Multi-Agent AI

Multiple specialized agents collaborating on complex tasks.

## Quick Start

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=your-key
python main.py
```

## Agents

| Agent | Role |
|-------|------|
| **Planner** | Breaks tasks into steps, assigns to agents |
| **Researcher** | Analyzes topics, provides insights |
| **Coder** | Writes clean, working code |
| **Reviewer** | Reviews and provides feedback |

## Architecture

```
Task → Planner → [Researcher, Coder, ...] → Reviewer → Result
```

## Usage

```python
from main import MultiAgentOrchestrator

orchestrator = MultiAgentOrchestrator()
result = orchestrator.run("Build a REST API for todo items")
```

## Features

- Role-based agent specialization
- Automatic task decomposition
- Context passing between agents
- Conversation logging

## Extend

- Add more specialized agents
- Implement agent voting/consensus
- Add async parallel execution
