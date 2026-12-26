# Jydoka

From Kettlebrook Software.

AI agents that follow written policy often fail where the policy itself is unclear. We find those places, have a person who owns the policy settle each one, write the answer down, and test that the agent keeps to it.

On the public τ³-bench banking test (97 customer service cases, four rounds each), Claude Sonnet 5.6 with our notes averaged **86.9%** and got **76.3%** of cases right all four times.

**Read these numbers with care.** They are our own and not verified. We developed on these same 97 cases, so they show performance on known cases, not new ones. Counting one conversation the model declined and the test reran as a failure, they are 86.6% and 75.3%.

- `hosted_agent.py` connects the public test to our hosted agent. It needs an access token; ask us for one.
- The full conversations: [download](https://github.com/meritview/jydoka/releases/download/v1/claude-sonnet-5-6_banking_knowledge_alltools_gpt-5.2_4trials.json) (51 MB). SHA-256 `53ce576b110b5ca328436ac124e1a57899da0de138a0502c544694da07ac2e0d`.

Contact: hello@ranklyst.app
