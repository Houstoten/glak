# Let parts of one application call each other directly, or through events

Decide how one part of an application asks another part for something, or tells it that something happened.

## In short

**Usual way:** Direct function calls are the usual default inside one application, and we are fairly sure of this. Django's own documentation prefers them to its signals. For slow work after a change, such as an email, most teams start a background job instead of building an event system. Events become useful when several independent parts must react to the same change.

**Choices:**
- Direct calls through a clear interface. Fits when: The caller needs an answer, or must know that the work succeeded.
- Events for things that already happened. Fits when: Other parts react to a change, and the part that made the change should not know about them.

**Traps:**
- **Nobody reacts to a change that was not saved.** Without publish-after-commit, a customer gets a message about an order that was undone.
- **A failing listener does not undo or block the sender's work, unless that was decided.** Without a rule for errors, a broken statistics listener stops people from saving their work.
- **A reaction that matters survives a crash.** Without outbox, a restart between saving and sending loses the event, and nobody notices.

**Try first:** Register two listeners and make the first one fail. Expect: The sender and the second listener behave as you decided, and the error is logged with the event name.

**Sources:**
- Django documentation, signals: "Where possible you should opt for directly calling the handling code, rather than dispatching via a signal." https://docs.djangoproject.com/en/5.2/topics/signals/
- Martin Fowler, after a meeting of senior developers at the consultancy Thoughtworks, 2017: The developers compared many client systems built with events, which were both praised and disliked. Events made parts independent and were easy to start with. When one business process ran through several events, people could often understand it only by watching the live system. https://martinfowler.com/articles/201701-event-driven.html
- grafana/grafana: Direct calls for requests between services. Events stay for things that already happened. https://github.com/grafana/grafana/blob/66252926d87d/contribute/backend/communication.md#L3-L4
- openedx/openedx-platform: The certificates app reacts to events such as a failed grade. https://github.com/openedx/openedx-platform/blob/ad395e648746/lms/djangoapps/certificates/signals.py#L99-L105

## Choices
- **Direct calls through a clear interface.** Fits when: The caller needs an answer, or must know that the work succeeded. Costs: The caller depends on the other part.
- **Events for things that already happened.** Fits when: Other parts react to a change, and the part that made the change should not know about them. Costs: Harder to follow in the code. An event inside one process can be lost in a crash unless it is stored. A stored event can arrive late, twice or out of order.

## What most teams do
Direct function calls are the usual default inside one application, and we are fairly sure of this. Django's own documentation prefers them to its signals. For slow work after a change, such as an email, most teams start a background job instead of building an event system. Events become useful when several independent parts must react to the same change.

**The examples below:** Grafana follows the usual way by calling directly when it needs an answer. Open edX uses more events than an ordinary application because many separate apps and outside services react to the same facts.
- Django documentation, signals (official docs): "Where possible you should opt for directly calling the handling code, rather than dispatching via a signal." A widely used framework tells its users to prefer a direct call to its own in-process events. https://docs.djangoproject.com/en/5.2/topics/signals/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Martin Fowler, after a meeting of senior developers at the consultancy Thoughtworks, 2017:** The developers compared many client systems built with events, which were both praised and disliked. Events made parts independent and were easy to start with. When one business process ran through several events, people could often understand it only by watching the live system. "The problem is that it can be hard to see such a flow as it's not explicit in any program text." **For you:** Use an event to announce a fact. If the sender expects a certain action, or several steps form one process, write the steps as direct calls in one place. https://martinfowler.com/articles/201701-event-driven.html
- **Chris Kiehl, a developer who led a team to a system built on stored events, 2019:** His team stored every change as an event and let other services read the same events. After a year in production, each change of an event could break its readers, and it was hard to see how the parts worked together. "In practice, this manages to somehow simultaneously be both extremely coupled and yet excruciatingly opaque." **For you:** Do not let others read your internal events. Publish a few stable events made for them. If you only want work to happen later, he says a plain queue is enough. https://chriskiehl.com/article/event-sourcing-is-hard
- **37signals, the company behind Basecamp and HEY, 2023:** In Basecamp, code that runs automatically when a record is saved creates helper records and an audit trail. The team keeps this for small extra tasks and uses an ordinary object with direct calls when the work has several steps. "you don't want to orchestrate complex flows using callbacks" **For you:** Automatic reactions inside one application are fine for a small side task such as an audit record. Keep the main steps visible as direct calls. https://dev.37signals.com/globals-callbacks-and-other-sacrileges/

Not found: No first-hand report was found from a company that replaced events with direct calls inside one application.

## Patterns in it
- [Service Layer](patterns/service-layer.md): Gives a part one clear interface that other parts call directly.
- [Domain Event](patterns/domain-event.md): Describes something that already happened, so other parts can react without the sender knowing them.
- [Outbox Pattern](patterns/outbox.md): Stores an event together with the change, so that a crash does not lose it.
- [Observer](patterns/observer.md): The form of events inside one process. Listeners register for an event and are called one after another, as in both examples.
- [Dependency Injection](patterns/dependency-injection.md): Gives a part the interfaces it calls directly, so that each dependency is visible. Grafana replaced its request bus with this.
- [Publish After Commit](patterns/publish-after-commit.md): Sends the event only when the change is saved, so that nobody reacts to a change that was undone.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a second delivery of a stored event harmless.
- [Event-Driven Architecture](patterns/event-driven-architecture.md): That page decides when to announce an event and when to call directly.
- [Mediator](patterns/mediator.md): The Grafana example on that page is the move away from a central bus that passed on requests.

## Related pages
- [Break a circular dependency between modules or services](break-a-circular-dependency.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Tell people about events without flooding them](notify-people-without-flooding-them.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)

## How it fits together
Our summary, not evidence.
1. Ask what the sender needs. If it needs an answer, or must stop when the work fails, use a direct call. If something has happened and the sender does not care who reacts, an event fits.
2. For a call, define a small interface and pass it in when the part is created. Do not look it up through a global object.
3. For an event, use a name in the past tense and give it ids and the facts that listeners need. Do not put a hidden command in it, such as "SendEmailNow".
4. Decide what happens when a listener fails. Find out whether your event tool passes the error to the sender, stops the other listeners, or hides it.
5. Decide whether the reaction may be lost. If not, save the event in the same transaction as the change and let a worker deliver it. Make the listener safe to run twice.
6. If it may be lost, still send it only after the change is saved, and keep slow work out of the listener.
7. Keep one place that lists every event with its senders and listeners.
8. To replace one way with the other, change one caller at a time and remove the old path at the end, as Grafana did.

## What must stay true
- **Nobody reacts to a change that was not saved.** Without publish-after-commit, a customer gets a message about an order that was undone.
- **A failing listener does not undo or block the sender's work, unless that was decided.** Without a rule for errors, a broken statistics listener stops people from saving their work.
- **A reaction that matters survives a crash.** Without outbox, a restart between saving and sending loses the event, and nobody notices.

## Tests worth having
- **Listener throws:** Register two listeners and make the first one fail. Expect: The sender and the second listener behave as you decided, and the error is logged with the event name.
- **Change is undone:** Send an event inside a transaction, then roll the transaction back. Expect: No listener acts.
- **Crash after saving:** Stop the process right after the change is saved. Expect: An important event is delivered after the restart. A second delivery changes nothing.
- **Slow listener:** Make one listener wait ten seconds. Expect: The user's request does not become ten seconds slower.

## grafana/grafana
Grafana, a dashboard and observability platform with a Go backend. License: AGPL-3.0-only.

**Chose:** Direct calls for requests between services. Events stay for things that already happened.

**Limits of this example:** Grafana's old bus carried requests that needed an answer. That is a different use from announcing events, so this is no argument against events in general. Its events run inside the same process and are not stored. A listener that fails returns its error to the sender, and later listeners are not called.

**Code and documents:**
- The current rule for requests. https://github.com/grafana/grafana/blob/66252926d87d/contribute/backend/communication.md#L3-L4
- Traces of the old way stayed in the code after the change. https://github.com/grafana/grafana/blob/66252926d87d/contribute/backend/communication.md#L54-L57
- What events are still used for. https://github.com/grafana/grafana/blob/66252926d87d/contribute/backend/communication.md#L95
- Listeners are called one after another. The first error ends the loop, and the sender gets it. https://github.com/grafana/grafana/blob/66252926d87d/pkg/bus/bus.go#L63-L72

**What the authors wrote** (the part after the quote is our reading):
- 2022-01-17 (issue): "This should increase the type safety of the backend and enable further refactoring." The authors' reason for replacing the bus with direct calls. The compiler can check a method call, but not a message sent to a general bus. https://github.com/grafana/grafana/issues/44130
- 2022-04-08 (pull request, merged): "Yes, this marks the end of bus era at Grafana." The last use of the bus for requests was removed after a series of small changes, one service at a time. https://github.com/grafana/grafana/pull/47511
- 2022-06-14 (pull request, merged): "but now this dependency becomes direct and explicit" This is about the part of the bus that still carries events. It is now passed in like other dependencies. The author traced a confusing error to the hidden global variable and accepted a visible dependency instead. https://github.com/grafana/grafana/pull/50765

## openedx/openedx-platform
Open edX, a large Django application for online courses. License: AGPL-3.0-only.

**Chose:** The certificates app reacts to events such as a failed grade.

**Limits of this example:** These are Django signals. By default they run in the same process as the sender, so they separate the code but do not make the work independent or safe against a crash. The same app also reacts to some events from a message broker.

**Code and documents:**
- Certificates react to a grade event, so the part that sends it does not have to call certificates. https://github.com/openedx/openedx-platform/blob/ad395e648746/lms/djangoapps/certificates/signals.py#L99-L105
- The sender. It uses send_robust for the general event, which catches errors from listeners. It uses send for "passed" and "failed", which lets such an error stop the grade code. https://github.com/openedx/openedx-platform/blob/ad395e648746/lms/djangoapps/grades/course_grade_factory.py#L184-L203

**What the authors wrote** (the part after the quote is our reading):
- 2024-10-02 (pull request, merged): "It's approval should only trigger the certificate generation here and not other listeners that care about IDV." IDV means checking a person's identity. Two weeks earlier, several kinds of approval had been joined into one shared event. New listeners then would have reacted to approvals that were not meant for them, so the team went back to separate events. https://github.com/openedx/openedx-platform/pull/35580

## Lessons
- Ask whether it is a request or a fact. Grafana calls directly for requests and uses events for facts.
- An event is also an interface. Open edX used one event for several kinds of approval, but its listeners needed to tell them apart.
- If the reaction must not be lost, such as a message about a payment, an event inside one process is not enough. See pay-and-notify.

## What this does not show
Neither example measures speed or reliability before and after. Neither shows a stored event; see pay-and-notify for that. We read the code and did not run it. The flow, invariants and tests are our own summary.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/direct-calls-or-events/
