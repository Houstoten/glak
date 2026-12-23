# Document Store

Store each record as one nested document, often JSON, that holds what the application reads together, so that a whole object is loaded and saved in one operation.

Also called: Document Database, NoSQL Document Database, JSON Database, MongoDB Data Model, Embedded Documents

## In a real project: RocketChat/Rocket.Chat
A team chat server that stores its data in MongoDB.

- What it does: A message is one document. It holds the text, the author's id and username, mentions, attachments and links to files, so showing a message needs no join with the users.
- Limits: The username is a copy. When a user is renamed, all messages, rooms and subscriptions with the old name must be updated.
- The form of a message is described in code. The author's data is stored inside, beside optional lists. https://github.com/RocketChat/Rocket.Chat/blob/64bb74339399/packages/core-typings/src/IMessage/IMessage.ts#L165-L180
- What one rename must change in messages, rooms, subscriptions and support agents. https://github.com/RocketChat/Rocket.Chat/blob/64bb74339399/apps/meteor/server/lib/users/saveUserIdentity.ts#L156-L171
- 2023-10-11 (commit): "fix: use setImmediate to handle username update" The updates after a rename can now run in the background, after the request. Our interpretation is that they took too long. If the process stops in between, old names can remain. https://github.com/RocketChat/Rocket.Chat/commit/4a59798da850

## Problem
Some objects have a changing or nested form, such as a form with custom fields, a product with different attributes, or a page made of blocks. In relational tables they become many small tables, or many columns that are mostly empty. Reading one object needs several joins, and each new kind of field needs a schema change.

## How it works
Keep the object as one document in a collection, found by its id and by indexes on inner fields. Design documents from the way the application reads. Put parts inside the document when they belong to it, are read with it and are limited in number. Keep a reference (an id) when the other thing is shared, grows without limit or changes on its own. A change to one document is atomic. Changes to several documents need a transaction or must tolerate a moment of difference. The database may not ask for a schema, but the application still has one, so check documents when they are written.

## Fits when
- Objects are read and saved as a whole, and their form differs from record to record
- Most requests find one object by id or by a few known fields
- Examples are content, product catalogs, user-defined forms, settings and device data

## Leave it out when
- Only some fields are flexible; first try a JSON column, such as jsonb in PostgreSQL, in the relational database you already have
- The data has many relations, and questions about it change often
- Rules must hold over many records, such as in accounting and stock
- The only reason is that relational databases do not scale; most applications never reach that limit

## Costs
- Relations between documents are weaker. Foreign keys are usually missing, and joins are limited or slower
- Copied names and values become old unless code updates them everywhere
- Without checks, different versions of the same record collect over the years
- Reports over many kinds of documents are harder than SQL over tables
