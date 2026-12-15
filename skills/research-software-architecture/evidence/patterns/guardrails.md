# Guardrails

Apply layered validation at LLM input and output boundaries to prevent adversarial manipulation, unsafe content generation, data leakage, and format violations.

Also called: AI Safety Rails, LLM Input/Output Validation, Prompt Safety Pipeline, Content Safety Filters

## Problem
Large language models process natural language instructions and data together without clear separation, making them inherently susceptible to a wide range of attacks and failure modes.

## How it works
Interpose a multi-stage validation pipeline around language model calls, operating at three boundaries: input (pre-processing), processing (in-flight), and output (post-processing). Each stage applies specialized checks using a combination of static rules (regex patterns, allowlists, blocklists), lightweight classifier models (encoder-based injection detectors, toxicity classifiers), and LLM-as-a-Judge evaluation. Input guardrails sanitize and validate user prompts before they reach the model, detecting prompt injection, jailbreaks, off-topic content, toxic language, and PII.

## Fits when
- Any production LLM application that processes untrusted user input
- Customer-facing chatbots, virtual assistants, and conversational AI where content safety is a requirement
- Agentic AI systems with tool access, where compromised agents could take real-world actions on external systems
- RAG pipelines where retrieved documents may contain injected content that could manipulate model behavior

## Leave it out when
- Internal-only tools with fully trusted users and no sensitive data exposure risk
- Batch processing pipelines where human review of all outputs already provides a safety layer
- Prototyping and experimentation phases where latency overhead from validation is unacceptable
- Simple completion tasks with no user-facing interaction and no security or compliance requirements

## Costs
- Adds latency to every LLM interaction, with each guard check introducing milliseconds to seconds of overhead depending on mechanism
- False positives block legitimate user requests, degrading user experience and reducing the effective utility of the application
- No single guardrail technique is fully adversary-resistant, as research has demonstrated high bypass rates with sufficient adversarial attempts using techniques like Best-of-N jailbreaking
- Requires ongoing maintenance as new attack vectors emerge, including encoding obfuscation, typoglycemia, and multimodal injection
