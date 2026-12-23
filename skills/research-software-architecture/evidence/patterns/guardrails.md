# Guardrails

Apply layered validation at LLM input and output boundaries to prevent adversarial manipulation, unsafe content generation, data leakage, and format violations.

Also called: AI Safety Rails, LLM Input/Output Validation, Prompt Safety Pipeline, Content Safety Filters

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Treats document text as untrusted. Make it required if the model can also call tools.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Treats text from users and web pages, and the reply itself, as data that cannot be trusted.
- [Let an AI agent run commands and change files without losing control](../let-an-ai-agent-use-tools-safely.md): Flags suspicious input or known dangerous commands. It is an extra filter and does not replace the sandbox.
- [Keep hidden instructions in outside text from causing harm or leaking data](../limit-prompt-injection-and-data-leaks.md): Looks for suspicious input or output, often with another model. It finds some attacks and misses others, so never give the model more rights because a filter is in place.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Treats customer data as untrusted text. Required if the data contains text that other people wrote.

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

## Instead of it
- [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md): A wrong action is costly or cannot be undone.
- [Constitutional AI](constitutional-ai.md): Align LLM behavior by having the model critique and revise its own outputs against explicit natural-language principles, replacing human preference annotation with AI-generated feedback.
- [Red Teaming](red-teaming.md): Systematically probe AI systems with adversarial inputs to discover safety vulnerabilities, jailbreaks, prompt injections, bias, and harmful outputs before deployment.

## Often used together in the pages
[Red Teaming](red-teaming.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [Timeout](timeout.md), [Audit Log](audit-log.md), [Permission-Aware Retrieval](permission-aware-retrieval.md), [Idempotent Operations](idempotent-operations.md)
