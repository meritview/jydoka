"""A tau2 agent that is answered by a hosted service. This is the whole client.

It sends the service the policy, the tool list and each new message, and turns the service's answer back into a tau2 message.
The customer simulator, the tools, the knowledge base and the grading all run here, unchanged. It never sends the task, the
expected actions, the score or anything about the evaluation.

  export HOSTED_AGENT_URL=https://...      export HOSTED_AGENT_TOKEN=...
  python hosted_agent.py run --domain banking_knowledge --retrieval-config alltools --agent hosted --agent-llm hosted \\
      --user-llm gpt-5.2 --user-llm-args '{"reasoning_effort": "low"}' --num-trials 4 --seed 300 --save-to hosted_banking
"""
import os, time, uuid

import requests
from tau2.agent.llm_agent import LLMAgent, LLMAgentState
from tau2.data_model.message import AssistantMessage, MultiToolMessage, ToolCall
from tau2.registry import registry

URL, TOKEN = os.environ["HOSTED_AGENT_URL"].rstrip("/"), os.environ["HOSTED_AGENT_TOKEN"]
RETRY = (408, 429, 500, 502, 503, 504)


class HostedState(LLMAgentState):
    session: str = ""
    turn: int = 0
    sent: int = 0


class HostedAgent(LLMAgent):
    def get_init_state(self, message_history=None):
        return HostedState(system_messages=[], messages=list(message_history or []), session=uuid.uuid4().hex)

    def _generate_next_message(self, message, state):
        state.messages.extend(message.tool_messages if isinstance(message, MultiToolMessage) else [message])
        new = [m for m in state.messages[state.sent:] if state.turn == 0 or m.role != "assistant"]
        body = {"session": state.session, "turn": state.turn, "messages": [
            {"role": m.role, "content": m.content, "tool_calls": [{"name": c.name, "arguments": c.arguments} for c in (getattr(m, "tool_calls", None) or [])] or None} for m in new]}
        if state.turn == 0: body.update(policy=self.domain_policy, tools=[t.openai_schema["function"] for t in self.tools])
        started = time.perf_counter()
        for attempt in range(6):
            try: r = requests.post(URL + "/v1/turn", json=body, headers={"Authorization": "Bearer " + TOKEN}, timeout=1500)
            except requests.RequestException: r = None
            if r is not None and r.status_code == 200: break
            if r is not None and r.status_code not in RETRY + (409,): r.raise_for_status()
            time.sleep(min(60, 5 * 2 ** attempt))
        else: raise RuntimeError("the hosted agent did not answer")
        out = r.json(); state.sent = len(state.messages) + 1; state.turn += 1
        calls = [ToolCall(id="call_" + uuid.uuid4().hex[:20], name=c["name"], arguments=c["arguments"]) for c in out.get("tools") or []]
        return AssistantMessage(role="assistant", content=out.get("say"), tool_calls=calls or None, cost=out.get("cost_usd") or 0.0, generation_time_seconds=time.perf_counter() - started)


registry.register_agent_factory(lambda tools, domain_policy, **k: HostedAgent(tools=tools, domain_policy=domain_policy, llm=k.get("llm") or "hosted", llm_args={}), "hosted")

if __name__ == "__main__":
    from tau2.cli import main
    main()
