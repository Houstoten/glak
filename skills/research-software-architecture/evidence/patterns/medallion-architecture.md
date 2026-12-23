# Medallion Architecture

Pass analytical data through named layers, usually raw, cleaned and ready for reports, so that everyone knows how far a table can be trusted and each layer can be rebuilt.

Also called: Bronze Silver Gold, Medallion Layers, Multi-Hop Architecture, Raw, Staging and Mart Layers

## In a real project: catalyst-cooperative/pudl
PUDL, a pipeline that turns public data about the US energy system into clean tables for analysis.

- What it does: Each table belongs to one of three layers, raw, core or out, and its name starts with the layer. Raw is close to the source, core is cleaned and well structured, and out has wide tables for users.
- Limits: PUDL does not use the names bronze, silver and gold. Its output is mostly files and a SQLite database, not a lakehouse.
- What belongs in the raw layer, and how the core layer cleans it. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/docs/dev/naming_conventions.rst#L36-L56
- The output layer is built from the core layer and is meant for users. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/docs/dev/naming_conventions.rst#L120-L124
- 2023-12-16 (pull request, merged): "merged in together to avoid major headaches for downstream users" Adding layers to the names of existing tables broke the queries of users, so all renames were merged together. Choose the names early. https://github.com/catalyst-cooperative/pudl/pull/2818

## Problem
A lake or warehouse grows to hundreds of tables. Some are exact copies of a source, some are half cleaned, some feed the board report, and the names do not tell which. People build reports on raw tables that change without notice. The same cleaning is written five times. When a number is wrong, nobody can find the step that broke it.

## How it works
Give each table one of a few layers and let data move in one direction. Bronze keeps what the source sent, almost unchanged, with the load time. Silver holds cleaned records with correct types, without duplicates, still in detail. Gold holds tables shaped for a business question, often a star schema or summaries. Each layer reads only from the layers before it, so silver and gold can be built again from bronze. Most people get access to gold and some to silver. The names are only a convention. Raw, staging and mart mean about the same, and the rules are what matters.

## Fits when
- Several sources feed several reports or models, and more than one person builds tables
- Raw data must be kept, so that results can be checked or built again

## Leave it out when
- You have a few tables; one raw schema and one reporting schema are enough
- The data serves an application directly and not analysis
- The layers would exist only as names, without tests, owners or access rules

## Costs
- The same data is stored several times, and each step adds delay
- The names promise quality that only tests and owners can provide
- Simple data is forced through steps that change nothing
