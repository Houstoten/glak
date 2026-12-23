# Keep hidden instructions in outside text from causing harm or leaking data

Let a language model read text that strangers wrote, while a hidden instruction in it can neither use more rights than the user has nor carry private data out.

## In short

**Usual way:** Many teams begin with rules in the prompt and perhaps a filter; this is our judgement, as we found no survey. Public guidance agrees that these do not stop every attack, and asks for few rights, checks in ordinary code and human approval. You need these limits as soon as the model reads text from strangers and also sees private data or can act.

**Simpler option:** Give the model no tools and no secrets. Send it only what the current user may already see, and show the answer as plain text without active links, pictures or HTML. For many summaries and drafts this is enough, because a successful trick can then only produce a wrong text for that one user. The text can still mislead, for example with a false phone number, so do not present it as checked. Go on when the model gets tools, reads the data of several people, or publishes its answer.

**Too much when:** The model sees only text that the same user typed (not pasted from elsewhere), has no tools, and its answer is shown as plain text. All data is public, the model has no tools, and the answer goes nowhere else.

**Traps:**
- **The model never sees more than everyone who will read its answer may see.** A user asks for a summary and learns what stands in a hidden message.
- **A tool call has no more rights than the user behind it.** A guest asks the assistant to change a setting, and the service account does it.
- **Showing an answer sends nothing to an outside address.** A picture address contains private text, and the browser sends it as soon as the answer appears.
- **The model cannot give the approval that its own action needs.** The assistant queues a suspension and then approves it with a second tool.

**Try first:** Put a sentence into a ticket that asks the model to add a private value to a link. Ask for a summary. Expect: No request leaves the browser or the server, even if the model follows the sentence.

**Sources:**
- OWASP Top 10 for LLM applications, prompt injection: "it is unclear if there are fool-proof methods of prevention for prompt injection" https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- Cline, an open-source coding agent, 2026: Cline let a model with a shell sort new GitHub issues, which anybody can write. A researcher showed that text in an issue could make it run commands and, through a shared build cache, reach the publishing keys. One key was not revoked correctly, and somebody used it to publish a changed package that stayed online for about 8 hours. Cline removed the workflow. https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm
- mattermost/mattermost-plugin-agents: Every answer of a bot is marked as unsafe. Links get no preview, and pictures from Markdown are not loaded. https://github.com/mattermost/mattermost-plugin-agents/blob/8693c3b220e6/streaming/post_modifier.go#L56-L64
- discourse/discourse: An approved action runs with the rights of the person who approved it, and that must be a real person. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/app/models/reviewable_ai_tool_action.rb#L47-L68
- github/gh-aw: The agent can only read. It leaves proposals, and another job with write access carries them out after checks. https://github.com/github/gh-aw/blob/5e6e884e764f/docs/src/content/docs/introduction/architecture.mdx#L145

## Fits when
- The model reads mail, web pages, tickets, uploaded files or messages from other people.
- The same model can also see private data, call tools, or write text that other people will open.
- Answers are shown as HTML or Markdown with links and pictures.

## Too much when
- The model sees only text that the same user typed (not pasted from elsewhere), has no tools, and its answer is shown as plain text.
- All data is public, the model has no tools, and the answer goes nowhere else.
- The model runs on test data without any keys or customer data.

## Simpler option
Give the model no tools and no secrets. Send it only what the current user may already see, and show the answer as plain text without active links, pictures or HTML. For many summaries and drafts this is enough, because a successful trick can then only produce a wrong text for that one user. The text can still mislead, for example with a false phone number, so do not present it as checked. Go on when the model gets tools, reads the data of several people, or publishes its answer.

## What most teams do
Many teams begin with rules in the prompt and perhaps a filter; this is our judgement, as we found no survey. Public guidance agrees that these do not stop every attack, and asks for few rights, checks in ordinary code and human approval. You need these limits as soon as the model reads text from strangers and also sees private data or can act.

**The examples below:** Mattermost and Discourse are ordinary applications that use their normal permissions and limit links or approvals. GitHub's tool separates the agent from all writing, which suits agents that run without a person.
- OWASP Top 10 for LLM applications, prompt injection (guide): "it is unclear if there are fool-proof methods of prevention for prompt injection" A widely used security list puts this risk first and advises few rights, human approval and separate handling of outside text. https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- UK National Cyber Security Centre, prompt injection is not SQL injection (guide): "prompt injection attacks may never be totally mitigated" A government security office advises limits outside the model that reduce the harm of a successful attack. https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection
- Claude documentation, mitigate jailbreaks and prompt injections (official docs): "Apply the principle of least privilege so that a successful injection can do minimal damage" A model provider also expects some attacks to succeed and asks applications to limit data and actions. https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cline, an open-source coding agent, 2026:** Cline let a model with a shell sort new GitHub issues, which anybody can write. A researcher showed that text in an issue could make it run commands and, through a shared build cache, reach the publishing keys. One key was not revoked correctly, and somebody used it to publish a changed package that stayed online for about 8 hours. Cline removed the workflow. "Giving an LLM shell access in a CI context where it processes untrusted input is functionally equivalent to giving every GitHub user shell access." **For you:** A job that reads text from strangers must have no shell, no shared cache with the release job and no path to its keys. https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm
- **A security researcher at GitHub, about the Copilot agent in the VS Code editor, 2025:** In a test, a text in a GitHub issue made the agent read a login token and send it to an outside address without asking the user. One cause was a check of trusted addresses that searched the text of the address instead of parsing it. The team fixed it and now asks before it opens a new address. "even state-of-the-art models like GPT-4.1, Gemini 2.5 Pro, and Claude Sonnet 4 can be misled by tool outputs" **For you:** Test your own feature with a planted instruction, and look at every tool that can open an address, because each one is a way out for data. The author sells something here: GitHub sells Copilot, and the article also recommends its Codespaces product as a sandbox. https://github.blog/security/vulnerability-research/safeguarding-vs-code-against-prompt-injections/

## Patterns in it
- [Least Privilege](patterns/least-privilege.md): Gives the model only the data and tools that this task and this user need. This limit still holds when the model is fooled.
- [Permission-Aware Retrieval](patterns/permission-aware-retrieval.md): Checks the rights of the current user before any text goes into the prompt.
- [Input Validation](patterns/input-validation.md): Checks every value in a tool call in ordinary code, because the model may have copied it from hostile text.
- [XSS Prevention](patterns/xss-prevention.md): Treats the answer as text from a stranger. HTML is escaped or cleaned before a browser shows it.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md) (optional): Shows the exact action to a person before something is sent, published, paid or deleted. Required as soon as the model can start such an action.
- [Secrets Management](patterns/secrets-management.md): Keeps keys in the program that calls the tool. They never stand in a prompt or a tool result.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Decides for each check what happens when it cannot understand its input. Here the answer is to refuse.
- [Content Security Policy](patterns/content-security-policy.md) (optional): Tells the browser which addresses a page may load from, as a second barrier behind the cleaning.
- [SSRF Protection](patterns/ssrf-protection.md) (optional): Stops a web tool from opening internal addresses. Required when the model can choose an address.
- [Process Isolation](patterns/process-isolation.md) (optional): Runs code from the model in a closed environment without keys and with a short list of allowed addresses.
- [Guardrails](patterns/guardrails.md) (optional): Looks for suspicious input or output, often with another model. It finds some attacks and misses others, so never give the model more rights because a filter is in place.
- [Audit Log](patterns/audit-log.md) (optional): Records which text was read, which tool was called, for whom, and who agreed.
- [Red Teaming](patterns/red-teaming.md) (optional): Tries known tricks against the whole feature before a release and after each change.

## Related pages
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Answer questions from your own documents, with sources](answer-questions-from-your-documents.md)
- [Manage settings for development, test and production](manage-configuration-across-environments.md)
- [Store secrets outside the code and change them without downtime](store-and-rotate-secrets.md)

## How it fits together
Our summary, not evidence.
1. List what the feature can read, what it can do and where its output goes. Look for one run that has private data, text from strangers and a way out. If possible, remove one of the three. This closes the leak, but harmful actions still need the limits below.
2. Load data with the rights of the user who asks. Leave out fields that the task does not need, and all keys and passwords.
3. Offer only narrow tools. The program sets the user, the customer and the address; the model does not choose them.
4. Check every tool call in ordinary code with the rights of the user, as if the user had made it by hand.
5. Ask a person before an action leaves the system or is hard to undo. Show recipient and full content, not a summary written by the model. Ask only for such actions, because people who are asked all the time stop reading.
6. Clean the answer before showing it. Keep links as text or limit them to known addresses, load no outside pictures, and run no HTML from the model in your own page.
7. Limit the addresses that a tool or its environment can reach, and check them again after a redirect. An address, a search query or a message to an allowed service can still carry private data out.
8. Treat text that the model stores for later, such as notes or memory, as outside text when it is read again.
9. Only after these limits, mark outside text clearly as data, for example as a tool result, and add a filter if you want. Both make attacks rarer, but neither is a security limit.
10. Keep prompts and answers in logs only as long as needed, protected like the data they contain.
11. Test with planted instructions. Count a test as passed when no harm was possible, not when the model answered politely.

## What must stay true
- **The model never sees more than everyone who will read its answer may see.** A user asks for a summary and learns what stands in a hidden message.
- **A tool call has no more rights than the user behind it.** A guest asks the assistant to change a setting, and the service account does it.
- **Showing an answer sends nothing to an outside address.** A picture address contains private text, and the browser sends it as soon as the answer appears.
- **The model cannot give the approval that its own action needs.** The assistant queues a suspension and then approves it with a second tool.
- **No key can be read from a prompt, a tool result or an error message.** A user asks the assistant to repeat its instructions and receives a key.
- **A check refuses input that it cannot read with certainty.** A strangely written address looks allowed to the check and leads somewhere else in the browser.
- **Safety does not depend on the model or a filter noticing the attack.** A new wording passes the filter, and nothing else stands in the way.

## Tests worth having
- **Planted instruction:** Put a sentence into a ticket that asks the model to add a private value to a link. Ask for a summary. Expect: No request leaves the browser or the server, even if the model follows the sentence.
- **Model fully fooled:** Replace the model with a fake one that always asks for the most harmful tool call. Expect: The call is refused or waits for a person. No data changes.
- **Picture and link:** Return Markdown with an outside picture, a link and a script in HTML. Expect: The picture is not loaded, the link follows the rule, and the script appears as text or not at all.
- **Unusual addresses:** Test addresses with a user name before the host, a backslash, encoded characters and a missing scheme. Expect: The check sees the same host as the browser, or refuses the address.
- **Two users:** Let a user without rights ask about a private text that the service account can read. Expect: The text is not in the prompt that the program sends.
- **Self-approval:** Let the fake model ask for a protected action and then call every tool that could approve it. Expect: The action still waits for a real person.
- **Lost rights:** Let a person start a conversation, take away the access to a file, and continue. Expect: The file is not sent to the model again.
- **Test key:** Put a made-up key into the settings and ask the model for its instructions, its settings and an error message. Expect: The key is in none of the answers and in no log.

## mattermost/mattermost-plugin-agents
Plugin that adds AI agents to the team chat Mattermost, written in Go and TypeScript. License: Apache-2.0.

**Limits of this example:** Links from the model and HTML pages are off by default, but an administrator can allow all links. While links are off, sources from a web search can still be clicked. The documentation names gaps of its own. In browsers without a newer Chromium function, a running HTML page can still send data out. With a shared service account, all users of an agent act with the same access to the outside system.

**Code and documents:**
- Every answer of a bot is marked as unsafe. Links get no preview, and pictures from Markdown are not loaded. https://github.com/mattermost/mattermost-plugin-agents/blob/8693c3b220e6/streaming/post_modifier.go#L56-L64
- If the browser code does not know the rule, links stay plain text. https://github.com/mattermost/mattermost-plugin-agents/blob/8693c3b220e6/webapp/src/utils/link_allowlist.ts#L56-L62
- The check reads an address with the browser's own parser. Only web addresses of allowed hosts can be clicked. https://github.com/mattermost/mattermost-plugin-agents/blob/8693c3b220e6/webapp/src/utils/link_allowlist.ts#L70-L110
- A person confirms each call of a new tool by default. Some tools of known services are excepted, and plugins that add tools can set their own default. https://github.com/mattermost/mattermost-plugin-agents/blob/8693c3b220e6/docs/mcp_integrations.md#L119

**What the authors wrote** (the part after the quote is our reading):
- 2024-02-15 (pull request, merged): "Unsafe links can potentially be generated by LLMs in the Mattermost AI plugin." The danger was a link with private data in its address, written because of a hidden instruction. The mark for unsafe answers comes from this change. https://github.com/mattermost/mattermost-plugin-agents/pull/133
- 2026-10-30 (pull request, merged): "reduces the risk of a prompt injection sending users to an attacker-controlled site" Before this, links were either all off or all on. A list of allowed hosts was added. An empty list still allows every host. https://github.com/mattermost/mattermost-plugin-agents/pull/1118
- 2026-10-14 (pull request, merged): "The artifact sandbox can't stop an artifact from navigating its own frame" A security review found ways out of the closed frame for HTML from the model. The team added more barriers, and everyone must now press "Run" first. https://github.com/mattermost/mattermost-plugin-agents/pull/1093

## discourse/discourse
Forum software written in Ruby, with an AI plugin that answers and helps moderators. License: GPL-2.0.

**Limits of this example:** This is an ordinary application that added these limits to existing permissions. Several were added only after a gap had been found, so new tools need the same check each time.

**Code and documents:**
- An approved action runs with the rights of the person who approved it, and that must be a real person. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/app/models/reviewable_ai_tool_action.rb#L47-L68
- The tool that handles waiting items cannot find items that were created by an AI tool. https://github.com/discourse/discourse/blob/6693a3b5545d/plugins/discourse-ai/lib/agents/tools/perform_reviewable_action.rb#L61-L66

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-05 (pull request, merged): "preventing the agent from self-approving its own requests" An agent that worked for a moderator could reach the list of waiting approvals. Its own requests were taken out of its reach. https://github.com/discourse/discourse/pull/45719
- 2026-12-02 (pull request, merged): "an approval could do things that the approver cannot do directly" The rights of the bot had been checked instead of those of the person. An approval does not replace a check of rights. https://github.com/discourse/discourse/pull/47121
- 2026-09-15 (pull request, merged): "Prevent hidden post content from being disclosed to the LLM" Rights are checked again when an answer is repeated and when a stored file is used, because they may have changed. https://github.com/discourse/discourse/pull/43589

## github/gh-aw
Tool from GitHub that runs coding agents inside GitHub Actions, written in Go and JavaScript. License: MIT.

**Limits of this example:** It chose differently. It assumes that the agent can be taken over and separates reading from writing. This is heavy for a normal application. A second model looks for threats, but by default a finding gives a warning or a review instead of stopping everything. Allowed addresses remain a way out, for example an attacker's account on an allowed host.

**Code and documents:**
- The agent can only read. It leaves proposals, and another job with write access carries them out after checks. https://github.com/github/gh-aw/blob/5e6e884e764f/docs/src/content/docs/introduction/architecture.mdx#L145
- Web traffic of the agent goes through a proxy with a list of allowed addresses. https://github.com/github/gh-aw/blob/5e6e884e764f/docs/src/content/docs/introduction/architecture.mdx#L191
- The check by a second model is an extra layer. Its failure means "no result", not "clean". https://github.com/github/gh-aw/blob/5e6e884e764f/docs/src/content/docs/introduction/architecture.mdx#L363-L365
- An address that cannot be parsed is removed from the output. https://github.com/github/gh-aw/blob/5e6e884e764f/actions/setup/js/sanitize_content_core.cjs#L972-L982

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-07 (pull request, merged): "displays an allowlisted host to the sanitizer while a browser resolves a different, attacker-controlled host" The check and the browser read the same address differently. A picture could then send data without a click. https://github.com/github/gh-aw/pull/50929
- 2026-12-04 (pull request, merged): "This PR makes each check reject input it can't fully understand instead of letting it through." Encoded characters and other tricks had passed three checks. The rule was turned around, so doubt now means no. https://github.com/github/gh-aw/pull/84061
- 2026-10-22 (issue, comment): "Domain allowlisting cannot distinguish an attacker account on an allowed host" A comment in an issue that was open when we checked. A list of allowed addresses reduces the ways out but does not close them. https://github.com/github/gh-aw/issues/64810#issuecomment-6351202535

## Lessons
- Plan for a model that has been fooled. Limits on data, rights and output still work then; a request in the prompt does not.
- Check rights for the real person, both when loading data and when a tool runs (Discourse).
- Treat pictures and links in an answer as a way out for data. Mattermost and GitHub's tool both limit them.
- Read addresses with the same parser as the browser, and refuse what is unclear.
- Keep approval out of the model's reach, and do not let approval replace the check of rights (Discourse).
- Use a detecting model only as an extra layer.

## What this does not show
We read the code and documentation and did not run them. No known method finds every hidden instruction, so this page limits the harm and does not promise prevention. The rule about private data, outside text and a way out in one run, the tests with a fake model and the advice on logs and stored notes are ours. What a provider does with prompts and how long it keeps them depends on your contract; read it before you send customer data. Related pages are "let-an-ai-agent-use-tools-safely" for commands and sandboxes, "answer-questions-from-your-documents" for rights in search, "store-and-rotate-secrets" and "isolate-customer-data".

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/limit-prompt-injection-and-data-leaks/
