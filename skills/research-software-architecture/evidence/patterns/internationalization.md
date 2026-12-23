# Internationalization

Keep user-facing text and formats outside the program logic, so that translators can add languages and regions without code changes.

Also called: i18n, Localization, l10n, Translations, Multi-Language Support, Message Catalog

## Seen in these pages
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Keeps texts, plural forms and the formats of dates and numbers outside the code, for each language.

## In a real project: zulip/zulip
Zulip, a team chat application translated by volunteers.

- What it does: Every text that a user sees, also errors and emails, is marked as a whole sentence. The web application uses ICU messages for plurals, and lint checks look for unmarked text.
- Limits: Landing pages, help pages and update messages are left out on purpose to save the time of the volunteers. The rules also depend on two template systems that Zulip uses.
- Why sentences must not be cut into pieces. Word order, punctuation and numbers differ between languages. https://github.com/zulip/zulip/blob/4351355c35c1/docs/translating/internationalization.md#L49-L61
- English is the fallback language. A missing translation is expected and is not reported as an error. https://github.com/zulip/zulip/blob/4351355c35c1/web/src/i18n.ts#L16-L31
- 2025-07-16 (commit): "Remove translations which had bogus empty plurals." Some translations had every plural form present but empty, so a user could see no text at all. Our reading is that translation files need automatic checks too. https://github.com/zulip/zulip/commit/f87479703de8

## Problem
Text is written directly in templates and code, and sentences are built by joining pieces. In another language the word order differs, a number needs one of several plural forms, and dates and prices look wrong. Adding a second language then means searching the whole program, and nobody knows which text was missed.

## How it works
Every text that a user sees goes through a translation function. A tool collects these messages in one file per language, called a message catalogue, and translators fill in the others. A message is a whole sentence with named places for values. It uses the plural rules of each language, for example with ICU message format. Dates, numbers, currencies and sorting come from the language data of the platform, such as Intl in JavaScript. For each request or user the program chooses a locale, which means language plus region, from the saved setting, the address or the browser, and has a fallback.

## Fits when
- The product has, or will soon have, users in more than one language or region
- The law or a customer requires certain languages

## Leave it out when
- One language is planned; write clear text in the templates, and only format dates, numbers and money through the platform
- Only long articles need translation; store one version per language in the content system
- An internal tool whose users all share a working language

## Costs
- Each new text needs a message and time for translation, so some text is missing or old
- Layouts must stand longer words, and right-to-left scripts if you support them

## Often used together in the pages
[Timeout](timeout.md), [Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Adapter](adapter.md), [Strategy](strategy.md), [Value Object](value-object.md)
