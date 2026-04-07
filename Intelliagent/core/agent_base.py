"""
IntelliAgent Core: Base Agent and Orchestrator
"""

import asyncio
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime


class AgentRole(Enum):
    """Agent role definitions"""
    REASONING = "reasoning"
    RESEARCH = "research"
    VERIFICATION = "verification"
    SYNTHESIS = "synthesis"
    ORCHESTRATOR = "orchestrator"


class TaskStatus(Enum):
    """Task execution status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    VERIFIED = "verified"


@dataclass
class Message:
    """Message structure for agent communication"""
    sender: str
    recipient: str
    content: Any
    message_type: str = "query"
    metadata: Dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Task:
    """Task definition for workflow execution"""
    task_id: str
    description: str
    assigned_agent: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: int = 5
    dependencies: List[str] = field(default_factory=list)
    result: Any = None
    metadata: Dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class BaseAgent(ABC):
    """Base class for all IntelliAgent agents"""

    def __init__(self, agent_id: str, role: AgentRole, config: Dict[str, Any]):
        self.agent_id = agent_id
        self.role = role
        self.config = config
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.memory: List[Message] = []
        self.is_active = False

    @abstractmethod
    async def process(self, task: Task) -> Any:
        """Process a task and return result"""
        pass

    async def send_message(self, message: Message):
        """Send message to another agent"""
        await self.message_queue.put(message)
        self.memory.append(message)

    async def receive_message(self) -> Message:
        """Receive message from queue"""
        return await self.message_queue.get()

    def get_capabilities(self) -> List[str]:
        """Return agent capabilities"""
        return []

    async def start(self):
        """Start agent processing loop"""
        self.is_active = True

    async def stop(self):
        """Stop agent processing"""
        self.is_active = False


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


# Example usage
if __name__ == "__main__":
    config = {
        "model": "claude-sonnet-4-20250514",
        "temperature": 0.7
    }

    orchestrator = WorkflowOrchestrator(config)
    print("IntelliAgent Orchestrator initialized")
    print(f"Ready to orchestrate multi-agent workflows")