import asyncio
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from core.agent_base import BaseAgent, Task, TaskStatus

class WorkflowOrchestrator:
    """
    Orchestrates multi-agent workflows with intelligent task decomposition,
    dependency management, and adaptive execution strategies.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.agents: Dict[str, BaseAgent] = {}
        self.tasks: Dict[str, Task] = {}
        self.workflows: Dict[str, List[Task]] = {}
        self.execution_history: List[Dict] = []

    def register_agent(self, agent: BaseAgent):
        """Register an agent with the orchestrator"""
        self.agents[agent.agent_id] = agent
        print(f"Registered agent: {agent.agent_id} ({agent.role.value})")

    async def decompose_task(self, query: str, domain: Optional[str] = None) -> List[Task]:
        """
        Decompose complex query into subtasks using AI-powered planning
        """
        # This would use Claude API to intelligently break down tasks
        # For now, basic decomposition structure

        subtasks = []

        # Research phase
        research_task = Task(
            task_id=f"research_{datetime.now().timestamp()}",
            description=f"Research and gather information about: {query}",
            assigned_agent="research_agent",
            priority=1,
            metadata={"domain": domain}
        )
        subtasks.append(research_task)

        # Reasoning phase
        reasoning_task = Task(
            task_id=f"reason_{datetime.now().timestamp()}",
            description=f"Analyze and reason about gathered information",
            assigned_agent="reasoning_agent",
            priority=2,
            dependencies=[research_task.task_id],
            metadata={"query": query}
        )
        subtasks.append(reasoning_task)

        # Verification phase
        verification_task = Task(
            task_id=f"verify_{datetime.now().timestamp()}",
            description=f"Verify facts and consistency",
            assigned_agent="verification_agent",
            priority=3,
            dependencies=[reasoning_task.task_id]
        )
        subtasks.append(verification_task)

        # Synthesis phase
        synthesis_task = Task(
            task_id=f"synthesize_{datetime.now().timestamp()}",
            description=f"Synthesize final response",
            assigned_agent="synthesis_agent",
            priority=4,
            dependencies=[verification_task.task_id]
        )
        subtasks.append(synthesis_task)

        return subtasks

    def get_executable_tasks(self) -> List[Task]:
        """Get tasks that can be executed (dependencies met)"""
        executable = []
        for task in self.tasks.values():
            if task.status == TaskStatus.PENDING:
                # Check if all dependencies are completed
                deps_met = all(
                    self.tasks.get(dep_id, Task("", "")).status == TaskStatus.COMPLETED
                    for dep_id in task.dependencies
                )
                if deps_met:
                    executable.append(task)
        return executable

    async def execute_task(self, task: Task) -> Any:
        """Execute a single task"""
        agent = self.agents.get(task.assigned_agent)
        if not agent:
            raise ValueError(f"Agent {task.assigned_agent} not found")

        task.status = TaskStatus.IN_PROGRESS
        print(f"Executing task {task.task_id} with {agent.agent_id}")

        try:
            result = await agent.process(task)
            task.result = result
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            return result
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.metadata["error"] = str(e)
            raise

    async def execute_workflow(self, query: str, domain: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute complete workflow for a query
        """
        workflow_id = f"workflow_{datetime.now().timestamp()}"

        # Decompose into tasks
        tasks = await self.decompose_task(query, domain)

        # Register tasks
        for task in tasks:
            self.tasks[task.task_id] = task

        self.workflows[workflow_id] = tasks

        # Execute tasks in dependency order
        results = {}
        while True:
            executable = self.get_executable_tasks()
            if not executable:
                break

            # Execute tasks concurrently where possible
            task_results = await asyncio.gather(
                *[self.execute_task(task) for task in executable],
                return_exceptions=True
            )

            for task, result in zip(executable, task_results):
                if isinstance(result, Exception):
                    print(f"Task {task.task_id} failed: {result}")
                else:
                    results[task.task_id] = result

        # Compile final result
        final_result = {
            "workflow_id": workflow_id,
            "query": query,
            "domain": domain,
            "tasks_completed": len([t for t in tasks if t.status == TaskStatus.COMPLETED]),
            "total_tasks": len(tasks),
            "results": results,
            "final_answer": results.get(tasks[-1].task_id) if tasks else None
        }

        self.execution_history.append(final_result)
        return final_result

    def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get status of a workflow"""
        tasks = self.workflows.get(workflow_id, [])
        return {
            "workflow_id": workflow_id,
            "tasks": [
                {
                    "task_id": t.task_id,
                    "status": t.status.value,
                    "agent": t.assigned_agent
                }
                for t in tasks
            ]
        }