# Show changes in open browser tabs at once, without gaps after a lost connection

Send each committed change to the open tabs of the users who may see it, and bring a tab back to the correct state after a network failure, a sleeping laptop, a slow connection or a server restart.

## In short

**Usual way:** Many pages only fetch data again at intervals and when the tab gets focus, which some query libraries do by default. When a page must change at once, most teams use the live part of their framework, such as SignalR, Action Cable or Laravel broadcasting, or a hosted service. This is our judgement; the sources show the tools and not their share. Numbered events and replay after a lost connection are needed when a missed event is harmful and a full reload is too slow.

**Simpler option:** Fetch the data again every 15 to 60 seconds and when the tab gets focus, using an ETag so that unchanged replies are small. If that is too slow, push only "this changed" and let the tab fetch the data. A missed message is then fixed by the next fetch. When you need a push, use the ready part of your framework first, such as SignalR, Action Cable or Laravel broadcasting, or a hosted service. They handle connections and channels. The access check and the reload after a lost connection remain your work.

**Too much when:** Data that is 30 seconds old is acceptable. Only one user sees the data, and changes come from the same tab.

**Traps:**
- **A published change reaches an open tab without the user reloading the page.** websocket. Two people edit the same card, and neither sees the other's change.
- **It does not matter which server saved the change and which holds the connection.** Updates work in testing with one server, but in production some users never get them.
- **A browser never shows a change that was not saved.** The transaction fails, but a message stays on other people's screens until they reload.
- **A user receives only events that they may see at that moment.** A person removed from a private channel keeps receiving its messages in an open tab.

**Try first:** Disconnect a browser, create five changes, and reconnect within the buffer time. Expect: Exactly those five changes appear, in order, without a full reload of the state.

**Sources:**
- TanStack Query documentation, window focus refetching: "TanStack Query automatically requests fresh data for you in the background" https://tanstack.com/query/latest/docs/framework/react/guides/window-focus-refetching
- Trello, a product for shared task boards, soon after its launch at Fog Creek, 2012: Trello used WebSocket, and plain polling for old browsers. Right after launch the WebSocket server behaved strangely under real load, so they went back to polling while they grew from 300 to 50,000 users in under a week. Later they returned to WebSocket. https://blog.trello.com/the-trello-tech-stack
- zulip/zulip: The event is sent only after the database transaction commits. https://github.com/zulip/zulip/blob/1759994e4382/zerver/tornado/django_api.py#L274-L291
- mattermost/mattermost: On return, the server sends missed events. If they are gone, it issues a new connection id. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/platform/web_conn.go#L892-L932

## Fits when
- Several people look at or edit the same data, such as chat, boards, documents or dashboards.
- A tab stays open for hours, and an old view leads to wrong decisions.
- More than one server handles requests, so the change and the browser are often on different servers.

## Too much when
- Data that is 30 seconds old is acceptable.
- Only one user sees the data, and changes come from the same tab.

## Simpler option
Fetch the data again every 15 to 60 seconds and when the tab gets focus, using an ETag so that unchanged replies are small. If that is too slow, push only "this changed" and let the tab fetch the data. A missed message is then fixed by the next fetch. When you need a push, use the ready part of your framework first, such as SignalR, Action Cable or Laravel broadcasting, or a hosted service. They handle connections and channels. The access check and the reload after a lost connection remain your work.

## What most teams do
Many pages only fetch data again at intervals and when the tab gets focus, which some query libraries do by default. When a page must change at once, most teams use the live part of their framework, such as SignalR, Action Cable or Laravel broadcasting, or a hosted service. This is our judgement; the sources show the tools and not their share. Numbered events and replay after a lost connection are needed when a missed event is harmful and a full reload is too slow.

**The examples below:** Zulip and Mattermost are chat products, so live updates are their main job and they built their own recovery. An ordinary dashboard or board can send a short message that something changed, and load the data again.
- TanStack Query documentation, window focus refetching (official docs): "TanStack Query automatically requests fresh data for you in the background" A widely used query library refreshes old data by default when the user returns to the tab. https://tanstack.com/query/latest/docs/framework/react/guides/window-focus-refetching
- ASP.NET Core documentation, SignalR overview (official docs): "SignalR automatically chooses the best transport method" The framework part handles the connection and falls back from WebSocket to server-sent events and long polling. https://learn.microsoft.com/en-us/aspnet/core/signalr/introduction
- Laravel documentation, broadcasting (official docs): "WebSockets are used to implement realtime, live-updating user interfaces" Another widely used framework has live events built in. https://laravel.com/docs/12.x/broadcasting

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Trello, a product for shared task boards, soon after its launch at Fog Creek, 2012:** Trello used WebSocket, and plain polling for old browsers. Right after launch the WebSocket server behaved strangely under real load, so they went back to polling while they grew from 300 to 50,000 users in under a week. Later they returned to WebSocket. "having a working short-polling system still seems like a very prudent fallback" **For you:** Build the simple polling path first and keep it working, because it carries you when the push channel fails. https://blog.trello.com/the-trello-tech-stack
- **Wolt, a food delivery company, 2023:** Wolt polled for order status and moved to WebSocket as it grew. When they changed the Redis setup, a server lost its Redis link without an error and browsers stayed connected but got no updates for a short time. They now check the Redis link in the health check, and a client that loses its connection polls again after a random delay. "The WebSocket server no longer received any PUB/SUB messages through the connection but did not terminate WebSocket connections" **For you:** Polling was enough for them at the start. With push, also check the link between your own servers, because the browser cannot see that it is broken. https://careers.wolt.com/blog/engineering/from-polling-to-websockets-improving-order-tracking-user-experience

## Patterns in it
- [WebSocket](patterns/websocket.md): Keeps a channel open from server to browser. Server-sent events or long polling can fill this role when data flows one way.
- [Publish-Subscribe](patterns/publish-subscribe.md): Carries each change from the server that saved it to every server that holds an interested connection.
- [Publish After Commit](patterns/publish-after-commit.md): Sends the event only after the database transaction commits.
- [Subscription Authorization](patterns/subscription-authorization.md): Checks for every event that this connection's user may see it now, not only when the connection opened.
- [Snapshot Then Subscribe](patterns/snapshot-then-subscribe.md): Starts collecting events before reading the first full state, then applies the collected events to that state.
- [Resumable Event Stream](patterns/resumable-event-stream.md) (optional): Numbers events per connection and keeps recent ones. The browser returns with its last number and gets the rest, or is told to reload. Without it, let the client load the current state again after each new connection.
- [Idempotent Operations](patterns/idempotent-operations.md): The browser applies events by record id and version, so an event already included in the loaded state changes nothing.
- [Heartbeat and Lease](patterns/heartbeat-lease.md): Sends regular small messages. Each side treats the connection as dead if none arrives within a time limit, even if it still looks open.
- [Backpressure](patterns/backpressure.md) (optional): Limits the events waiting for each connection. When the limit is reached, closes that connection instead of slowing the others. Needed when messages are large or frequent, or many clients are slow.
- [Retry](patterns/retry.md): Reconnects with growing, random delays, so that all tabs do not return at the same moment.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the event in the same transaction as the change, to cover a crash between commit and publish. Without it, such a crash leaves tabs outdated, with no gap in the numbers, until the next full load.
- [Graceful Shutdown](patterns/graceful-shutdown.md) (optional): Closes connections in small groups during a deployment.
- [Server-Sent Events](patterns/server-sent-events.md): The page names it as a way to fill the channel role when data flows only from server to browser.

## Related pages
- [Let several people edit the same document at the same time](edit-one-document-together.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Run background jobs with retries](background-jobs-with-retries.md)

## How it fits together
Our summary, not evidence.
1. The browser asks to connect. The server checks the user, creates an event buffer, and only then reads the full state.
2. The server applies events that arrived meanwhile, and returns the state, a connection id and the last event number.
3. When data changes, the server commits first, then publishes the event with the record's id and version.
4. Each server receives the event, finds its connections for that audience, and checks permission for each one.
5. If a server loses its own link to the publish-subscribe system, it closes its connections and drops their buffers, so that browsers reload. Connection numbers cannot reveal an event that never reached the server.
6. It gives the event the connection's next number, keeps it in the buffer, and sends it.
7. The browser applies events in order and remembers the last number. If a number is missing, it reconnects.
8. Both sides send heartbeats and close a connection that stays silent.
9. After a loss, the browser waits a random, growing time, then reconnects with its connection id and last number.
10. If the buffer still holds the next event, the server sends the rest. If not, it says so clearly, and the browser loads the full state again.
11. If a connection's queue is full, the server closes it. The browser then follows the same recovery path.

## What must stay true
- **A published change reaches an open tab without the user reloading the page.** websocket. Two people edit the same card, and neither sees the other's change.
- **It does not matter which server saved the change and which holds the connection.** Updates work in testing with one server, but in production some users never get them.
- **A browser never shows a change that was not saved.** The transaction fails, but a message stays on other people's screens until they reload.
- **A user receives only events that they may see at that moment.** A person removed from a private channel keeps receiving its messages in an open tab.
- **No change is lost between the first load and the first live event.** A message sent during page load is missing until the next reload.
- **After its connection is lost, the browser gets every event that reached the server meanwhile, or knows that it must reload its state.** The laptop wakes, new messages arrive, and the user does not know that ten earlier ones are missing.
- **Receiving an event that is already in the loaded state has no effect.** The unread count shows 2 for one message.
- **A dead connection is noticed within a known time.** A router drops the connection silently, and the page looks live but does not change for hours.
- **One slow browser does not delay others or use unlimited memory.** backpressure. One tab on a weak network fills the server's memory, and everyone is disconnected.
- **A server restart does not cause a second failure when everyone returns.** retry. Thousands of tabs reconnect and reload in the same second, and the restarted server fails again.

## Tests worth having
- **Short network loss:** Disconnect a browser, create five changes, and reconnect within the buffer time. Expect: Exactly those five changes appear, in order, without a full reload of the state.
- **Long network loss:** Disconnect a browser and create more changes than the buffer holds. Expect: The server refuses to resume, and the browser loads the full state and matches the database.
- **Change during page load:** Pause between reading the state and returning it, and commit a change in that moment. Expect: The change is visible once after loading.
- **Rolled-back transaction:** Prepare an event inside a transaction, then force the transaction to fail. Expect: No browser receives the event.
- **Crash between commit and publish:** Kill the server after the transaction commits and before the event is published. Expect: With an outbox, the event is sent after the restart. Without one, the tab stays outdated until its next full load, and this limit is documented.
- **Server loses the event system:** Cut one server's link to the publish-subscribe system, commit a change, and restore the link. Expect: Tabs on that server reload their state and show the change.
- **Lost access:** Remove a user from a private group while their tab is open, then post in the group. Expect: The tab does not receive the new post.
- **Revoked session:** Revoke a user's session on one server while their tab is connected to another server. Then create an event for them. Expect: The tab does not receive the event.
- **Silent connection:** Block all packets without closing the connection. Expect: Both sides detect it within the heartbeat limit, and the browser reconnects.
- **Slow reader:** Stop reading on one connection while sending thousands of events. Expect: Only that connection is closed; other users see no delay.
- **Restart with many clients:** Restart a server that holds several thousand connections. Expect: Reconnections are spread over time, and every tab ends with the correct state.

## zulip/zulip
Team chat server, written in Python with a TypeScript and JavaScript web client. Live updates use long polling, not WebSocket. License: Apache-2.0.

**Limits of this example:** Each browser has an event queue in the memory of one Tornado process. It is saved to disk at a planned stop, but a crash loses it, and the browser must then reload. Events go to that process through RabbitMQ after commit, without an outbox, so a crash between the two can lose an event without the browser knowing. The list of receiving users is chosen when the change is made. On delivery, only guests are checked again, and only for queues that follow all public channels. We found no size limit on a queue; unused queues are removed after a time, normally ten minutes. The browser confirms an event before applying it, so an error in its own code can still skip one.

**Code and documents:**
- The event is sent only after the database transaction commits. https://github.com/zulip/zulip/blob/1759994e4382/zerver/tornado/django_api.py#L274-L291
- The queue is created before the state is read; events that arrived meanwhile are then applied to that state. https://github.com/zulip/zulip/blob/1759994e4382/zerver/lib/events.py#L2217-L2267
- The browser's last number removes confirmed events; the rest are sent again. Impossible numbers give an error. https://github.com/zulip/zulip/blob/1759994e4382/zerver/tornado/event_queue.py#L820-L859
- A waiting request gets a heartbeat after 45 to 55 seconds, with a random part. https://github.com/zulip/zulip/blob/1759994e4382/zerver/tornado/event_queue.py#L302-L318
- If the queue no longer exists, the page reloads and keeps the unfinished message. Other errors are retried with a delay. https://github.com/zulip/zulip/blob/1759994e4382/web/src/server_events.js#L211-L252

**What the authors wrote** (the part after the quote is our reading):
- 2013-03-28 (commit): "This version has several limitations that are addressed in later commits in this series." The event system arrived as a series of small commits, each removing a known limit. This early history was imported from a private repository. https://github.com/zulip/zulip/commit/8f4eaa63ad72
- 2013-03-28 (commit): "Apply events in register()" The message gives no reason. We read it as closing the gap between reading the first state and receiving the first event. https://github.com/zulip/zulip/commit/f2b1de794038
- 2013-03-28 (commit): "This effectively implements a server-side timeout for get_events" We read it as ending each waiting request before something on the network ends it silently. https://github.com/zulip/zulip/commit/cec9c6f30d85
- 2024-09-20 (commit): "In most of the cases we don't want to send event in the case of rollbacks" The unsafe function had the simplest name. Renaming it made the after-commit version the obvious choice. https://github.com/zulip/zulip/commit/e763d065a345
- 2026-08-10 (commit): "Don't send new message events to unsubscribed guests." A queue that followed all public channels skipped the list of receivers, so guests could get messages from channels they had not joined or had left. A shortcut around the receiver list needs its own access check. https://github.com/zulip/zulip/commit/c03db8916456

## mattermost/mattermost
Team chat platform for self-hosting, with a Go server and a TypeScript web client. Live updates use WebSocket. License: AGPL-3.0-only AND Apache-2.0.

**Limits of this example:** Buffers are in server memory and small: 256 waiting and 128 sent events per connection. A server restart therefore means a full reload of state. While the server still thinks that the old connection is open, resuming fails and the browser also reloads its state. A connection that is half full silently loses less important events, such as typing and status changes. The authors describe one remaining gap for clients that move between several servers. The web client still fetches much of its state again after a successful resume. We did not check whether every event is published after commit. The server code is AGPL or commercial; the web client is Apache-2.0.

**Code and documents:**
- On return, the server sends missed events. If they are gone, it issues a new connection id. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/platform/web_conn.go#L892-L932
- Each event is checked for each connection, partly from cached memberships that are cleared on known changes. If a connection's queue is full, only that connection is closed. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/platform/web_hub.go#L783-L808
- A new connection id makes the browser reload its state. A wrong number makes it reconnect. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/webapp/platform/client/src/websocket.ts#L366-L422
- The delay grows after repeated failures and always has a random part. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/webapp/platform/client/src/websocket.ts#L244-L268
- State is loaded again after the server has registered the connection, so no event falls in between. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/webapp/channels/src/actions/websocket_actions.ts#L283-L297
- At a planned stop, connections are closed in groups over a set time, so that browsers do not all return at once. https://github.com/mattermost/mattermost/blob/0d64fc2f7d99/server/channels/app/platform/web_hub.go#L200-L217

**What the authors wrote** (the part after the quote is our reading):
- 2017-04-01 (commit): "Add sequence number to websocket connections and events" In this first version, a wrong number already made the browser load its state again. Resuming without a reload came four years later. https://github.com/mattermost/mattermost/commit/95da05a8c973
- 2021-04-15 (pull request, merged): "before it gets written to the wire, it is added to the dead queue" A successful write does not prove that the browser received the event, so sent events are kept for a possible resend. https://github.com/mattermost/mattermost/pull/17406
- 2022-07-11 (issue): "clearDeadQueue will return without reset the deadQueuePointer to 0" The position in the buffer was reset only if the buffer had been full. Tests should cover empty, part-full and full buffers. https://github.com/mattermost/mattermost/issues/20622
- 2024-12-05 (pull request, merged): "We do a cluster request to get the active and dead queues" Resuming first worked on one server only. With several, the new server must ask the others for the buffer. The authors name one case that this does not solve. https://github.com/mattermost/mattermost/pull/29489
- 2026-09-25 (commit): "Fix session cache invalidation not fully propagating to websocket connections" Each open connection keeps its own copy of the session. Clearing the shared cache did not clear these copies; now each connection loads its session again. https://github.com/mattermost/mattermost/commit/3b20966b6108
- 2026-12-18 (pull request, merged): "The reconnect listener's requests can be answered before the server registers the new connection, so events broadcast in between would be missed" While removing duplicate requests, the authors kept a second reload to protect the order "register first, then read". https://github.com/mattermost/mattermost/pull/41192

## Lessons
- Create the buffer first and read the state second. Zulip did this from the start; Mattermost kept a second reload for the same reason.
- Number the events. Without numbers, neither side can know that something is missing.
- Always have a full reload as the last resort, and make the server say clearly when it is needed. Both projects do this.
- A successful write does not mean that the browser received the event. Keep sent events until confirmed (Zulip) or for a limited number (Mattermost).
- An open connection may hold its own copy of the session or of the access rights. Clear that copy too when access changes (Mattermost).
- Close a slow connection instead of waiting for it (Mattermost).
- Give the safe function the obvious name. Zulip renamed the one that ignores rollbacks.
- Long polling can give the same guarantees as WebSocket. The numbering and recovery matter more than the transport.
- Resuming across several servers is a separate problem. Mattermost addressed most of it more than three years after the single-server version.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/push-live-updates-to-browsers/
