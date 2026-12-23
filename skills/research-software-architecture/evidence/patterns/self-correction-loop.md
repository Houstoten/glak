# Self-Correction Loop

Enable LLM agents to iteratively detect and fix errors in their own output by grounding the verification step in deterministic executable feedback rather than subjective self-critique.

Also called: Self-Debugging, Iterative Error Correction, Verify-Fix Loop, Code Self-Repair, Execute-Diagnose-Correct

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Allows at most one repair call when the reply has the wrong shape.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Sends the exact error back to the model and asks once more. Useful for a wrong value, useless for an answer that was cut off.

## In a real project: Aider-AI/aider
Aider, a coding assistant for the terminal.

- What it does: After an edit it runs a linter and, if switched on, the project's tests. The error text becomes the next message to the model, which then corrects its own edit.
- Limits: It asks the user before it tries to fix lint or test errors. Tests are off by default. After three rounds it stops, and the code may still be broken.
- The output of the failed tests is saved as the next message. https://github.com/Aider-AI/aider/blob/5dc9490bb35f/aider/coders/base_coder.py#L1616-L1622
- The loop and its limit. https://github.com/Aider-AI/aider/blob/5dc9490bb35f/aider/coders/base_coder.py#L932-L944
- 2024-05-18 (commit): "Add reflection tracking and limit to Coder class." The limit came about a day after the commit "added lint reflection". The message gives no reason; we read it as protection against endless rounds. https://github.com/Aider-AI/aider/commit/8f194c8313be
- 2025-04-22 (issue): "The `max_reflections` value is hardcoded to 3" A user asks for a setting because hard tasks may need more rounds. It was open when we checked. Make the limit a setting from the start. https://github.com/Aider-AI/aider/issues/3865

## Problem
LLM agents frequently produce outputs that contain functional errors — generated code fails to compile, extracted data violates schema constraints, SQL queries return wrong results, and structured outputs miss required fields.

## How it works
Structure the agent as a generate-verify-correct loop where verification is performed by an external deterministic oracle rather than by the LLM itself. In the Generate phase, the model produces an output — code, structured data, a query, or any artifact with objectively checkable properties.

## Fits when
- Code generation tasks where generated code can be executed in a sandbox and validated against test cases or expected outputs
- Structured data extraction where outputs must conform to a JSON Schema, XML Schema, or database constraint set and violations produce specific diagnostic messages
- SQL or query generation where the generated query can be executed against a database and results compared to expected output or schema
- API integration code where generated client calls can be tested against a live or mocked API endpoint with contract validation

## Leave it out when
- Subjective content generation — prose, creative writing, or marketing copy where no deterministic quality oracle exists
- Latency-critical real-time applications where even a single retry iteration exceeds acceptable response time
- Tasks where the verification infrastructure does not exist or cannot be provisioned within the deployment environment
- Simple deterministic tasks — format conversion, entity extraction, or classification where single-pass accuracy is sufficient

## Costs
- Infrastructure overhead — requires sandbox environments for code execution, test runner infrastructure, or validation toolchains beyond the LLM API itself
- Multiplicative latency — each iteration adds a full LLM generation call plus verification execution time, with typical loops requiring 1-4 iterations
- Verification scope limitation — the loop can only catch errors that the verifier detects; logical correctness issues that pass tests but violate intent remain invisible
- Context window accumulation — appending error diagnostics from each iteration consumes context, potentially degrading correction quality on later attempts

## Instead of it
- [Reflection](reflection.md): Take it when no program can check the result, for example for the quality of a text.
- [Constitutional AI](constitutional-ai.md): Align LLM behavior by having the model critique and revise its own outputs against explicit natural-language principles, replacing human preference annotation with AI-generated feedback.
- [Generator-Critic](generator-critic.md): Separate generation and evaluation into two decoupled LLM roles that iterate through structured feedback until outputs satisfy acceptance criteria or an iteration budget is exhausted.
- [Tree of Thought](tree-of-thought.md): Explore multiple reasoning paths as a tree of intermediate thoughts, using LLM self-evaluation and classical search algorithms to enable backtracking and deliberate problem solving.

## Often used together in the pages
[Prompt Versioning](prompt-versioning.md), [Structured Output](structured-output.md), [Retry](retry.md), [Timeout](timeout.md), [Adapter](adapter.md), [Agent Evaluation](agent-evaluation.md)
