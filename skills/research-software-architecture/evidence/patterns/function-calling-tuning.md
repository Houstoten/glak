# Function-Calling Tuning

Supervised fine-tuning of a small open-weights model on verified tool-call examples so it emits schema-conformant function calls at frontier-model reliability and a fraction of cost.

Also called: Tool-Use Fine-Tuning, Function-Calling Fine-Tune, Tool-Call Specialization, Function-Calling SFT

## In a real project: acon96/home-llm
Home LLM, a Home Assistant integration that controls a house with a local language model. The project also trains its own small models.

- What it does: It generates training conversations in which the model controls devices with tool calls. Some show a call with a wrong device name, the error, and a corrected call. The wrong call is marked so that the model does not learn it.
- Limits: The data comes from templates for one field, the smart home. Real users speak in more ways, so test with real requests too.
- The wrong call stays visible as context, but is not a training target. The corrected call is. https://github.com/acon96/home-llm/blob/83531a95fc4b/data/generate_data.py#L530-L552
- The training settings read this mark. https://github.com/acon96/home-llm/blob/83531a95fc4b/train/configs/functiongemma-270m.yml#L307-L312
- 2025-12-21 (commit): "add failure and refusal dataset examples" Our reading: a dataset with only perfect calls does not show the model how to recover or when to refuse. https://github.com/acon96/home-llm/commit/eee2a6ed114d

## Problem
Generic instruction-tuned models in the 1B-8B range emit malformed JSON, hallucinate function names that were never declared, drop required parameters, and confuse types such as emitting the integer five when the schema demanded the decimal zero point zero five.

## How it works
Fine-tune a small base model on a curated corpus where every example is a chat-formatted dialog containing a system message listing available tools as JSON Schema objects inside dedicated XML tags, a user request, and an assistant turn emitting a structured tool-call block followed optionally by a tool-response turn and a final synthesis. Add special tokens to the tokenizer such as the open and close markers for tool-call, tools, and tool-response so a single token signals each boundary, which makes streaming parsers trivial and prevents the model from drifting into prose mid-call.

## Fits when
- Frontier-API spend on tool-routing calls dominates inference cost and a ten-fold reduction would meaningfully change unit economics
- Deployment must run on-device, air-gapped, or under data-residency constraints that forbid sending tool payloads to external APIs
- The tool registry is relatively stable and large enough that schema drift between training and serving is manageable through scheduled re-tuning
- A reliable evaluation harness exists, combining a public leaderboard-style scorer with a private hold-out drawn from the actual production tool registry

## Leave it out when
- The agent loop fires only a handful of tool calls per session and frontier-API cost is negligible at expected volumes
- The tool registry changes daily and re-tuning cadence cannot keep up, in which case runtime tool discovery paired with grammar-constrained decoding is a better fit
- The team lacks an evaluation harness; shipping a fine-tuned function-caller without category-level metrics invites silent regressions
- General chat quality matters as much as tool routing and the available fine-tuning data is too small to avoid catastrophic forgetting of general capability

## Costs
- Demands a verified function-calling dataset where every example was checked for format validity, real execution success, and semantic agreement; replicating that pipeline is non-trivial and most public datasets contain unverified or stale schemas
- Aggressive supervised fine-tuning on tool data can degrade general reasoning and chat ability, requiring mixed-corpus training and evaluation against both function-calling and general benchmarks
- Public benchmarks are not the production tool registry; a model that scores ninety percent on the leaderboard can still fail on a custom registry whose schemas, naming conventions, and edge cases were absent from training
- Custom special tokens require tokenizer surgery and break compatibility with stock inference servers unless they use the matching chat template

## Instead of it
- [Structured Output](structured-output.md): Take it when the calls have a wrong format but the choice of tool is right.
- [Few-Shot Prompting](few-shot-prompting.md): Try it first. A few example calls in the prompt may be enough.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.

## Needs
- [Tool Use (Function Calling)](tool-use.md): The tools and their descriptions must be stable first, because the model learns them.

## Special form of
- [Fine-Tuning](fine-tuning.md): It is fine-tuning on examples of tool calls.
