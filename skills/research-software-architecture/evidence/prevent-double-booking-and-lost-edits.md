# Stop two users from booking the same thing or overwriting each other's changes

Let many users book limited things and edit shared records at the same time. One seat or time slot is sold once, no saved change disappears silently, and the user who loses gets a clear answer.

## In short

**Usual way:** For edits, the usual way is a version column that the framework checks when it saves, called optimistic locking. For bookings, it is a unique constraint or a short row lock in the database. Common frameworks and PostgreSQL document these ways, so we are fairly sure of them. Many simple forms have no check at all, and the last save wins. You need more, such as holds with an end time, when users pay before the booking is final.

**Simpler option:** For one item in fixed slots, add a unique constraint on item and slot, insert the booking, and treat the "duplicate" error as "someone was faster". For forms, add a version column and save only if the version is still the one the user opened. Neither needs a lock server.

**Too much when:** Only one person ever edits the record, or the last change may simply win, such as a personal display setting. Rare overbooking is accepted and someone sorts it out by hand. Then a count after the sale and an alert are enough.

**Traps:**
- **Two confirmed bookings never use the same seat or overlap for the same room.** Without a constraint or pessimistic-locking, two requests both see the seat as free and both save it. A check in the application alone does not help, because the other booking is not visible yet.
- **The number sold never exceeds the limit, also when people pay late.** Without pessimistic-locking before the count is read, ten buyers all see one ticket left. Without a new check after an expired hold, a late payment takes a place that was already sold again.
- **A saved change is never overwritten by someone who had not seen it.** Without optimistic-concurrency-control, a user opens a form, goes to lunch and saves. The changes of a colleague disappear and nobody gets a message.
- **Repeating a request does not create a second booking or a second payment.** Without idempotent-operations, a customer whose connection failed presses the button again and pays for two rooms.

**Try first:** Send 50 parallel requests from different users for the last seat, against the real database engine. Add a short wait between the check and the write. Expect: One booking exists. The other 49 get a clear "no longer available" answer. The test must fail when you turn the lock or constraint off.

**Sources:**
- Entity Framework Core documentation, concurrency conflicts: "EF Core implements optimistic concurrency, which assumes that concurrency conflicts are relatively rare." https://learn.microsoft.com/en-us/ef/core/saving/concurrency
- Konstantin, who makes Pronto, a small booking product, 2026: The code looked for a free slot and then saved the booking. A database trigger did not help either, because it could not see a booking that was not committed yet. Bookings without a chosen staff member passed the check. A lock per slot solved it, and five attempts at the same time no longer produced a double booking. https://www.indiehackers.com/post/two-customers-almost-booked-the-same-appointment-slot-in-my-saas-heres-the-one-line-bug-that-caused-it-c3db6243d6
- pretix/pretix: The rules for developers. Lock everything that becomes less available, only once in a transaction, and before the check. Waiting ends after 3 seconds. https://github.com/pretix/pretix/blob/8dcb625506a1/doc/development/implementation/locking.rst#L34-L59
- calcom/cal.diy: The key is made from start, end and host when an accepted booking is created. Cancelling removes the key, so the slot can be booked again. https://github.com/calcom/cal.diy/blob/ae027bb70e69/packages/prisma/extensions/booking-idempotency-key.ts#L6-L43
- opf/openproject: A task update without a version, or with a different one, is refused as a conflict. https://github.com/opf/openproject/blob/aca2b06e7fbe/app/contracts/work_packages/update_contract.rb#L63-L69

## Fits when
- Users book seats, rooms, appointments, tickets or the last items in stock.
- Two people can open the same form and save it one after the other.
- A payment, a retry or a background job can change the same record as a user.

## Too much when
- Only one person ever edits the record, or the last change may simply win, such as a personal display setting.
- Rare overbooking is accepted and someone sorts it out by hand. Then a count after the sale and an alert are enough.

## Simpler option
For one item in fixed slots, add a unique constraint on item and slot, insert the booking, and treat the "duplicate" error as "someone was faster". For forms, add a version column and save only if the version is still the one the user opened. Neither needs a lock server.

## What most teams do
For edits, the usual way is a version column that the framework checks when it saves, called optimistic locking. For bookings, it is a unique constraint or a short row lock in the database. Common frameworks and PostgreSQL document these ways, so we are fairly sure of them. Many simple forms have no check at all, and the last save wins. You need more, such as holds with an end time, when users pay before the booking is final.

**The examples below:** OpenProject follows the usual way for edits. Cal.diy uses a unique key, which is usual, but it covers only equal times. pretix is special because it sells limited tickets to many buyers at the same moment.
- Entity Framework Core documentation, concurrency conflicts (official docs): "EF Core implements optimistic concurrency, which assumes that concurrency conflicts are relatively rare." A widely used data library chose version checks, not locks, as its built-in way. https://learn.microsoft.com/en-us/ef/core/saving/concurrency
- Rails API, optimistic locking (official docs): "Active Record supports optimistic locking if the lock_version field is present." In Rails the team only adds one column to get this check. https://api.rubyonrails.org/classes/ActiveRecord/Locking/Optimistic.html
- PostgreSQL documentation, range types (official docs): "That constraint will prevent any overlapping values from existing in the table at the same time" PostgreSQL shows a constraint on a reservation table as the way to refuse overlapping times. https://www.postgresql.org/docs/current/rangetypes.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Konstantin, who makes Pronto, a small booking product, 2026:** The code looked for a free slot and then saved the booking. A database trigger did not help either, because it could not see a booking that was not committed yet. Bookings without a chosen staff member passed the check. A lock per slot solved it, and five attempts at the same time no longer produced a double booking. "It falls apart under real concurrency, because the check and the insert are two separate steps." **For you:** Test with several bookings at the same moment, and also with empty fields, because an empty value can pass a rule without an error. https://www.indiehackers.com/post/two-customers-almost-booked-the-same-appointment-slot-in-my-saas-heres-the-one-line-bug-that-caused-it-c3db6243d6
- **Shopify, a product for online shops, 2026:** Holds during checkout were in Redis and the stock was in MySQL. The two could not change together, so shops could sell too much or too little. Shopify moved the holds into MySQL with one row per unit, so buyers do not wait for the same row. It fixed the order of locks after deadlocks and ran both systems side by side before the change. "your existing database might already be enough" **For you:** Keep the hold and the stock in one database; one row per unit is needed only when many people buy the same item at once. https://shopify.engineering/scaling-inventory-reservations

Not found: A first-hand report about lost edits, where two people changed the same record. We found only guides and product documentation.

## Patterns in it
- [Pessimistic Locking](patterns/pessimistic-locking.md): Makes others wait while one transaction checks what is free and takes it. Needed when the limit is a count or a sum that no constraint can express.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Gives each record a version number. A save with an old number is refused, so a slow editor cannot erase a newer change. No lock is held while somebody types.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a double click, a client retry or a repeated payment message return the first result, not a second booking.
- [Atomic Read-Modify-Write](patterns/atomic-read-modify-write.md) (optional): Takes one from a stock counter in a single statement that also checks that something is left.
- [Finite State Machine](patterns/finite-state-machine.md) (optional): Lists the allowed changes between held, booked, paid, expired and cancelled, so a late message cannot revive an old booking without a check.
- [Scheduled Jobs](patterns/scheduled-jobs.md) (optional): Cleans up expired holds. Correctness must not depend on this job running on time.
- [Reconciliation](patterns/reconciliation.md) (optional): Finds payments without a valid booking, so they are refunded or handled by a person.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Run a scheduled job once when several servers are up](scheduled-jobs-across-servers.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)

## How it fits together
Our summary, not evidence.
1. Name each limited thing and its rule. One per slot, no overlapping times, or at most N in total.
2. Let the database enforce the rule where it can. Use a unique constraint for fixed slots. For free start and end times in PostgreSQL use an exclusion constraint, which refuses two rows for the same room whose time ranges overlap. Make the columns in the rule required: in most databases an empty value (NULL) passes a unique or exclusion rule without an error.
3. Store ranges with the start included and the end excluded, so 10:00 to 11:00 and 11:00 to 12:00 can both be booked. Leave cancelled rows out of the constraint. On a table in use, find and resolve existing conflicts first, or the constraint cannot be added.
4. For counts, start a transaction, lock the rows that hold the limit, then read what is free, then write. A value read before the lock may be old. Use the READ COMMITTED level, because in REPEATABLE READ even a read after the lock can show old data. If one booking locks several rows, always lock them in the same order.
5. Keep payment calls, emails and other slow work outside the transaction. Set a short limit for waiting on a lock, and ask the user to try again.
6. While the user pays, store a hold with an end time from the database clock. Every check must ignore expired holds. A constraint cannot look at the current time, so remove or release an expired hold in the same transaction that takes the slot.
7. When a payment succeeds, record the money first. If the hold has expired, check availability again under the lock. If the place is gone, refund or offer another one, and tell the user.
8. Give each booking attempt a key created by the client and store it with a unique constraint together with the result. The same key returns the same answer. Keep keys separate for each user, and refuse a known key with different content.
9. Send the version number with each form. Save with a condition on id and version and increase the version. If no row changed, return a conflict, keep the user's text, and show what changed.
10. Store moments that happened, and the start and end used for overlap checks, in UTC. For a future appointment also store the local time and the time zone name, because the rules for summer time can change.

## What must stay true
- **Two confirmed bookings never use the same seat or overlap for the same room.** Without a constraint or pessimistic-locking, two requests both see the seat as free and both save it. A check in the application alone does not help, because the other booking is not visible yet.
- **The number sold never exceeds the limit, also when people pay late.** Without pessimistic-locking before the count is read, ten buyers all see one ticket left. Without a new check after an expired hold, a late payment takes a place that was already sold again.
- **A saved change is never overwritten by someone who had not seen it.** Without optimistic-concurrency-control, a user opens a form, goes to lunch and saves. The changes of a colleague disappear and nobody gets a message.
- **Repeating a request does not create a second booking or a second payment.** Without idempotent-operations, a customer whose connection failed presses the button again and pays for two rooms.
- **An abandoned hold becomes free without any action by a person.** Without an end time that every check respects, a closed browser blocks the seat until the clean-up job runs, or forever if it does not.

## Tests worth having
- **Last place:** Send 50 parallel requests from different users for the last seat, against the real database engine. Add a short wait between the check and the write. Expect: One booking exists. The other 49 get a clear "no longer available" answer. The test must fail when you turn the lock or constraint off.
- **Partial overlap:** Book 10:00 to 11:00 and, at the same time, 10:30 to 11:30 for the same room. Then book 11:00 to 12:00. Expect: One of the first two is refused. If 10:00 to 11:00 won, 11:00 to 12:00 is accepted. If 10:30 to 11:30 won, it is refused.
- **Late payment:** Let a hold expire, sell the place to a second user, then deliver the first user's payment message twice. Expect: The payment is recorded once. The first booking is not confirmed, and the refund or manual task exists once.
- **Old form:** Open the same record in two browsers, save the first, then the second. Expect: The second save is refused. The user's text is still on the screen, and the newer change is in the database.
- **Repeated request:** Send the same booking request with the same key twice in parallel, and again an hour later. Expect: One booking exists. Each answer is the first result, or a clear "still in progress".
- **Clock change:** Book across both changes of summer time, including a local time that exists twice and one that does not exist. Expect: Overlaps are found correctly, and the application asks about or refuses the unclear time.

## pretix/pretix
pretix, a ticket shop for events with seats, limited quotas and vouchers. License: AGPL-3.0 with additional terms.

**Limits of this example:** Most of the protection is in application code that must take the lock, and later fixes in the repository correct places that did it in the wrong order. The locks on seats and quotas use a feature of PostgreSQL. More than 20 objects lead to a lock on the whole event. In the bank transfer and card message code we read, a late payment without a free place stays recorded, but no refund is started there. The numbers from the load test are the author's. We did not run the code.

**Code and documents:**
- The rules for developers. Lock everything that becomes less available, only once in a transaction, and before the check. Waiting ends after 3 seconds. https://github.com/pretix/pretix/blob/8dcb625506a1/doc/development/implementation/locking.rst#L34-L59
- Why the isolation level matters. In REPEATABLE READ a transaction keeps seeing old data, so a count can be wrong even after waiting for the lock. That level is used for reports only. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/helpers/database.py#L79-L92
- A seat is taken by an order or by a cart that has not expired. Expired carts are ignored without waiting for a clean-up. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/seating.py#L295-L312
- A payment that is confirmed twice is noticed under a row lock. The payment is saved before the order is checked. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/orders.py#L2136-L2148
- An order still waiting for payment can be paid. An expired one is first checked for free places, or refused if the organizer does not accept late payments. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/orders.py#L1271-L1276
- Two parallel payments for one place. One test turns the locks off and expects overselling, which proves that the other test can find the problem. https://github.com/pretix/pretix/blob/8dcb625506a1/src/tests/concurrency_tests/test_order_paid_locking.py#L79-L115
- A repeated API request with the same key gets the stored answer. If the first one is still running, the client is told to try again. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/api/middleware.py#L62-L111

**What the authors wrote** (the part after the quote is our reading):
- 2023-09-11 (pull request, merged): "This puts an upper limit on the number of tickets sold per event per minute." The old lock was in Redis and covered the whole event. It also had to be kept until the database transaction ended, which was easy to get wrong. Locks in the database end with the transaction and cover single seats and quotas. In the author's test, throughput rose by up to 31% and almost all lock errors disappeared. With 20 locks for each request it was slower than before the change. https://github.com/pretix/pretix/pull/2408
- 2026-04-29 (pull request, merged): "obtained *before* the lock was taken, not afterwards" The lock was there, but the number of voucher uses had been read before it. Two orders could use the same last voucher. https://github.com/pretix/pretix/pull/6067

## calcom/cal.diy
Cal.diy, the open-source community edition of the Cal.com appointment scheduler. License: MIT.

**Limits of this example:** The unique key covers only bookings that are created as accepted, with exactly the same start, end and host. In the code we read, a booking that the host confirms later gets no key. In the code we read, we found no database rule for a partial overlap, such as 10:00 to 11:00 and 10:30 to 11:30. That depends on an earlier check. The hold is also a check followed by a write, so two visitors can still hold the same slot. A comment in the code says that holds for team events use the wrong users.

**Code and documents:**
- The key is made from start, end and host when an accepted booking is created. Cancelling removes the key, so the slot can be booked again. https://github.com/calcom/cal.diy/blob/ae027bb70e69/packages/prisma/extensions/booking-idempotency-key.ts#L6-L43
- The duplicate error from the database becomes a conflict answer (409). The English text for it tells the visitor to choose another time. https://github.com/calcom/cal.diy/blob/ae027bb70e69/packages/features/bookings/lib/service/RegularBookingService.ts#L1817-L1825
- A visitor who opens the form gets a hold with an end time, if nobody else holds the slot. https://github.com/calcom/cal.diy/blob/ae027bb70e69/packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts#L66-L103
- Events with several seats use another method. The booking row is locked while a seat is added. https://github.com/calcom/cal.diy/blob/ae027bb70e69/packages/features/bookings/lib/handleSeats/create/createNewSeat.ts#L45-L47

**What the authors wrote** (the part after the quote is our reading):
- 2024-02-26 (commit): "Move reschedule before the create so the idempotency key is unset" The key had to be freed before a moved booking could be created. A unique rule needs a plan for each way in which a booking ends. https://github.com/calcom/cal.diy/commit/d85e0b51e46a
- 2025-05-01 (pull request, merged): "Replaced attendee email with user ID when generating the booking idempotency key" The quoted summary was written by a tool. The first key contained the visitor's email. Our interpretation is that it stopped the same visitor from booking twice, but not two different visitors. With the host in the key, the second visitor is refused too. https://github.com/calcom/cal.diy/pull/21058
- 2025-02-26 (pull request, merged): "A slot could be reserved by multiple people which didn't make sense." The first version of holds had errors, and several people could hold the same slot. The same change shows a message on the form when the slot is gone, before the visitor sends it. https://github.com/calcom/cal.diy/pull/18935

## opf/openproject
OpenProject, a project management application with shared tasks, wiki pages and meetings. License: GPL-3.0-only.

**Limits of this example:** It refuses an old edit but does not merge the two texts. The user must copy the text and reload. The exclusion constraint protects days off for one person, not room bookings, and we did not find code that turns its error into a friendly message.

**Code and documents:**
- A task update without a version, or with a different one, is refused as a conflict. https://github.com/opf/openproject/blob/aca2b06e7fbe/app/contracts/work_packages/update_contract.rb#L63-L69
- The form carries the version that the user opened. https://github.com/opf/openproject/blob/aca2b06e7fbe/app/forms/wiki_pages/form.rb#L52-L54
- What the losing user reads. It says that somebody else changed the page and how to save the own text. https://github.com/opf/openproject/blob/aca2b06e7fbe/config/locales/en.yml#L5844-L5849
- An exclusion constraint. The database refuses two overlapping periods for the same user. Here the last day is included, because these are whole days. https://github.com/opf/openproject/blob/aca2b06e7fbe/db/migrate/20260219152519_add_user_non_working_times.rb#L43-L50

**What the authors wrote** (the part after the quote is our reading):
- 2021-01-19 (pull request, merged): "If the lock version is increased, it might happen while the user is still editing the description." A background job for an uploaded file raised the version, so the user got a conflict with the own upload. Changes that do not touch the edited fields should not raise it. https://github.com/opf/openproject/pull/8934
- 2026-08-27 (pull request, merged): "the new approach ensures that exactly one refresh will happen" For access tokens the project moved from version numbers to a lock. The other server may accept a refresh only once, so refusing the second save came too late. Use a lock when the work itself must not happen twice. https://github.com/opf/openproject/pull/24857

## Lessons
- Prefer a database constraint, because every code path must obey it. Cal.diy needed one for double bookings, and OpenProject uses one for overlapping dates.
- Check that the constraint covers the real rule. Equal start and end times are not the same as overlapping times.
- Lock first, then read. The pretix voucher error had a lock and still failed.
- Use version numbers for people who edit slowly, and locks for short work that must happen once. OpenProject uses both.
- A hold reduces disappointment but does not replace the final check. Decide early what happens to money that arrives after the hold ends.
- Prove that your test can fail. pretix keeps a test that sells too much when the locks are off.

## What this does not show
We read the code and did not run it. We did not check how the examples handle changes of summer time, and none of the linked code uses an exclusion constraint for rooms, so those steps are our advice. Refunding a late payment, refusing a known key with different content, and cleaning up old conflicts before adding a constraint are also our advice. No project measured how many double bookings or lost edits its method prevented.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/prevent-double-booking-and-lost-edits/
