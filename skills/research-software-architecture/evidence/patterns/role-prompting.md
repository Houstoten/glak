# Role Prompting

Assign a persona to a language model via the system message, steering tone, vocabulary, reasoning depth, and domain focus toward the assigned role.

Also called: Persona Prompting, System Prompting, Role-Play Prompting, Persona-Based Prompting

## In a real project: assafelovic/gpt-researcher
GPT Researcher, an agent that searches the web and writes long reports.

- What it does: Before the research, a model chooses a role that fits the question, such as finance analyst or travel guide, and writes the role text. That text becomes the system message when the report is written.
- Limits: It costs one more model call. The role sets the tone and focus; it adds no knowledge and no permission. We found no measurement in the project that shows better reports.
- The instruction for choosing a role, with the first of its examples. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/gpt_researcher/prompts.py#L489-L500
- The role is sent as the system message. https://github.com/assafelovic/gpt-researcher/blob/972de01cdb27/gpt_researcher/actions/report_generation.py#L296-L299
- 2026-12-17 (issue): "incorrectly falls back to `Default Agent` when an LLM response contains a complete, valid agent selection object followed by additional JSON metadata" A generated role is one more reply that code has to read. When that fails, a general role is used and the user may not notice. The issue was open when we checked. https://github.com/assafelovic/gpt-researcher/issues/2481

## Problem
Language models operating without role context produce generic responses that lack the domain-specific vocabulary, appropriate tone, audience calibration, and reasoning perspective that specialized applications demand.

## How it works
Embed a concise role definition in the system message or instruction prefix that describes who the model should be, including professional identity, domain expertise, communication style constraints, and behavioral boundaries. The model conditions all subsequent generation on this role context, activating learned associations between the named role and the communication patterns, vocabulary, reasoning strategies, and domain knowledge encoded in its training data.

## Fits when
- Customer-facing agents and chatbots that need consistent persona, tone, and behavioral boundaries throughout multi-turn conversations
- Domain-specific applications requiring appropriate vocabulary, reasoning depth, and communication conventions such as medical, legal, technical, or educational contexts
- Creative writing and content generation where matching a particular style, voice, or authorial perspective is the primary objective
- Multi-agent systems where distinct personas enable diverse reasoning perspectives on the same problem through ensemble approaches

## Leave it out when
- Pure factual accuracy tasks where persona assignment adds no measurable improvement and may introduce bias through overconfident domain-specific language
- Tasks where gender-neutral and unbiased outputs are critical and role stereotypes embedded in training data could contaminate results
- Applications using highly capable frontier models where baseline performance already matches persona-prompted output quality on structured tasks
- Contexts where the assigned role is poorly represented in the training data, producing inaccurate or stereotyped behavioral patterns

## Costs
- Does not reliably improve factual accuracy on knowledge-based tasks, with empirical studies of 162 personas across 9 LLMs finding no statistically significant accuracy gains over baseline
- Can reinforce stereotypes and biased behaviors because models learn role representations from datasets containing societal biases, with gendered roles showing measurable performance disparities
- Effectiveness diminishes with more capable frontier models where baseline performance already matches persona-prompted performance on structured tasks
- Tone and format are easier to steer than truth, allowing the model to convincingly adopt expert vocabulary while still hallucinating domain-specific claims

## Instead of it
- [Fine-Tuning](fine-tuning.md): Take it when a role text cannot keep the behaviour stable over many requests.
- [Few-Shot Prompting](few-shot-prompting.md): Take it when the format or style is easier to show than to describe.
- [Fine-Tuning on Trajectories](fine-tuning-on-trajectories.md): Distill logged production agent or LLM trajectories into supervised fine-tuning data, training a smaller student model that matches the teacher on a narrow task at a fraction of the cost.
