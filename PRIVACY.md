# Privacy

glak collects nothing. The plugin has no server, account, tracking or usage statistics, and its author does not see that you use it.

- **Research:** the script `glak.sh` reads only the files of the plugin. It uses no network and writes nothing.
- **Maps:** the scripts of `map-codebase` read your repository and write one HTML page and its description on your computer. They send nothing, with one exception: to check a quote from a pull request or issue, they ask GitHub for it through the `gh` tool. The finished page holds excerpts of your code. When it is opened, the browser loads fonts from Google and three.js from cdnjs, and those services see the visitor's address, but not the content of the page.
- **Your agent:** the company behind your coding agent processes your conversation and code under its own terms, as in any other session. The pages that glak shows become part of that conversation.
- **Web search:** in some cases your agent searches the web and opens pages, see the README. Those requests go from your agent to the search service and the websites, not to glak. The agent is told to use general words and never your code or names. This is an instruction, not a technical barrier. To switch it off, write "glak: no web search" in your `CLAUDE.md` or `AGENTS.md`.
- **Website:** glak.dev is static pages on the author's own server. It sets no cookies and loads nothing from other companies. It counts visits with shortened network addresses: https://glak.dev/privacy/
- **Issues:** what you write in an issue on GitHub is public.
- **Installers and directories** can count installations under their own rules.

Questions: ivan.husarov@gmail.com
