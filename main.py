#!/usr/bin/env python3
"""Multi-Agent AI - Multiple specialized agents collaborating on tasks."""
import json
from dataclasses import dataclass
from openai import OpenAI

@dataclass
class AgentConfig:
    name: str
    role: str
    system_prompt: str

AGENTS = {
    "planner": AgentConfig(
        name="Planner",
        role="planner",
        system_prompt="""You are a planning agent. Break down complex tasks into steps.
Output JSON: {"steps": ["step1", "step2", ...], "assigned_to": ["agent_name", ...]}
Available agents: researcher, coder, reviewer"""
    ),
    "researcher": AgentConfig(
        name="Researcher",
        role="researcher",
        system_prompt="""You are a research agent. Analyze topics and provide insights.
Be thorough but concise. Output findings as structured text."""
    ),
    "coder": AgentConfig(
        name="Coder",
        role="coder",
        system_prompt="""You are a coding agent. Write clean, working code.
Include comments. Output code in markdown code blocks."""
    ),
    "reviewer": AgentConfig(
        name="Reviewer",
        role="reviewer",
        system_prompt="""You are a review agent. Review work from other agents.
Provide constructive feedback. Output: {"approved": bool, "feedback": "..."}"""
    )
}

class Agent:
    def __init__(self, config: AgentConfig, client: OpenAI, model: str = "gpt-4o-mini"):
        self.config = config
        self.client = client
        self.model = model

    def run(self, task: str, context: str = "") -> str:
        messages = [
            {"role": "system", "content": self.config.system_prompt},
            {"role": "user", "content": f"Context:\n{context}\n\nTask: {task}" if context else task}
        ]
        response = self.client.chat.completions.create(model=self.model, messages=messages, temperature=0.7)
        return response.choices[0].message.content

class MultiAgentOrchestrator:
    def __init__(self, model: str = "gpt-4o-mini"):
        self.client = OpenAI()
        self.model = model
        self.agents = {name: Agent(cfg, self.client, model) for name, cfg in AGENTS.items()}
        self.conversation_log = []

    def log(self, agent: str, action: str, content: str):
        entry = {"agent": agent, "action": action, "content": content[:500]}
        self.conversation_log.append(entry)
        print(f"\n[{agent.upper()}] {action}")
        print(f"{content[:300]}{'...' if len(content) > 300 else ''}")

    def run(self, task: str) -> str:
        print(f"\n{'='*60}")
        print(f"Multi-Agent Task: {task}")
        print(f"{'='*60}")

        # Step 1: Planner creates the plan
        self.log("planner", "Creating plan", "...")
        plan_response = self.agents["planner"].run(task)
        self.log("planner", "Plan created", plan_response)

        try:
            plan = json.loads(plan_response.replace("```json", "").replace("```", "").strip())
        except:
            plan = {"steps": [task], "assigned_to": ["coder"]}

        context = f"Original task: {task}\n\nPlan: {json.dumps(plan, indent=2)}"
        results = []

        # Step 2: Execute each step with assigned agent
        for i, (step, agent_name) in enumerate(zip(plan.get("steps", []), plan.get("assigned_to", []))):
            agent_name = agent_name if agent_name in self.agents else "coder"
            agent = self.agents[agent_name]

            self.log(agent_name, f"Step {i+1}: {step[:50]}...", "Working...")
            step_context = context + f"\n\nPrevious results:\n" + "\n".join(results[-2:])
            result = agent.run(step, step_context)
            self.log(agent_name, "Completed", result)
            results.append(f"Step {i+1} ({agent_name}): {result}")

        # Step 3: Reviewer reviews the work
        review_context = context + "\n\nAll results:\n" + "\n---\n".join(results)
        self.log("reviewer", "Reviewing work", "...")
        review = self.agents["reviewer"].run("Review all the work done", review_context)
        self.log("reviewer", "Review complete", review)

        # Final summary
        summary = f"Task: {task}\n\nSteps completed: {len(results)}\n\nFinal review:\n{review}"
        return summary

    def export_log(self, path: str = "conversation_log.json"):
        with open(path, "w") as f:
            json.dump(self.conversation_log, f, indent=2)

def main():
    orchestrator = MultiAgentOrchestrator()

    task = "Create a Python function that calculates compound interest with monthly contributions"
    result = orchestrator.run(task)

    print(f"\n{'='*60}")
    print("FINAL RESULT")
    print(f"{'='*60}")
    print(result)

    orchestrator.export_log()

if __name__ == "__main__":
    main()
