# Self-Correction Loop

Enable LLM agents to iteratively detect and fix errors in their own output by grounding the verification step in deterministic executable feedback rather than subjective self-critique.

Also called: Self-Debugging, Iterative Error Correction, Verify-Fix Loop, Code Self-Repair, Execute-Diagnose-Correct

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
