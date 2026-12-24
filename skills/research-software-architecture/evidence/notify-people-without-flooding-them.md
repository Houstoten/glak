# Tell people about events without flooding them

Tell people about events by email, push or in the app, on the channels they chose, once per event and channel, and bundle what can wait.

## In short

**Usual way:** Most teams send each notification from a background job, by email or push, and store a copy for a list inside the product. Frameworks such as Laravel offer this directly. People can turn types on or off, but bundling is often added only later; that order is our judgement. You need bundles and waiting times when one person can get many messages in a few minutes, or when people start to turn everything off.

**Simpler option:** Save one notification row per person and event and show it in the app. Run one scheduled job that emails each person a single summary of rows that are still unread and not yet emailed, then marks them as emailed. Add push and per-channel timing when people ask for them.

**Too much when:** You only send a few fixed emails that a person asked for, such as a password reset or a receipt. A badge or a list inside the product is enough and nobody needs to be reached outside it.

**Traps:**
- **A person is contacted only on channels they left turned on.** strategy. People get emails they turned off, because each feature checks the settings in its own way or forgets to.
- **Nobody is told about an event that was not saved.** An email links to a comment that does not exist.
- **One event leads to at most one message per person and channel when there is no crash in the middle of a send.** The same mention arrives twice, once when it was written and once when the person closed the tab.
- **Events in one conversation within the waiting time give one email.** Twenty short chat messages become twenty emails.

**Try first:** Create twenty events for one person in one conversation within the bundling time. Expect: One email that covers all twenty.

**Sources:**
- Laravel documentation, notifications: "Notifications may also be stored in a database so they may be displayed in your web interface." https://laravel.com/docs/12.x/notifications
- Sentry, a product that reports errors in software, 2015: A burst of errors sent one email for each. Sentry now sends the first message at once and puts the following ones into a summary. Each project can set the shortest and the longest time between messages. https://blog.sentry.io/notification-digests/
- zulip/zulip: One function decides whether an event deserves an email. It returns the most important reason, or nothing if the person is active or no email setting applies. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/notification_data.py#L262-L289
- discourse/discourse: While a person has "do not disturb" on, the notification is put aside in a table instead of being passed to the email code. https://github.com/discourse/discourse/blob/4338bb06331a/app/models/notification.rb#L284-L292
- mattermost/mattermost: The email decision combines the general setting, the setting for the channel, muting and the person's current status. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/notification.go#L1214-L1246

## Fits when
- Events in the product concern particular people, such as a reply, a mention or an assigned task.
- One person can get many events in a short time, for example from a busy conversation.
- People can choose channels, and may already be looking at the thing you want to tell them about.

## Too much when
- You only send a few fixed emails that a person asked for, such as a password reset or a receipt.
- A badge or a list inside the product is enough and nobody needs to be reached outside it.
- Every event is an alarm for staff on duty. Those need acknowledgement and escalation, not bundling.

## Simpler option
Save one notification row per person and event and show it in the app. Run one scheduled job that emails each person a single summary of rows that are still unread and not yet emailed, then marks them as emailed. Add push and per-channel timing when people ask for them.

## What most teams do
Most teams send each notification from a background job, by email or push, and store a copy for a list inside the product. Frameworks such as Laravel offer this directly. People can turn types on or off, but bundling is often added only later; that order is our judgement. You need bundles and waiting times when one person can get many messages in a few minutes, or when people start to turn everything off.

**The examples below:** Discourse is closest to the usual way, with one job for each notification, a delay and a daily limit. Zulip and Mattermost are chat products with far more messages for each person, so they need bundles earlier.
- Laravel documentation, notifications (official docs): "Notifications may also be stored in a database so they may be displayed in your web interface." Sending by several channels and keeping a copy for the product is a ready feature of a common framework. https://laravel.com/docs/12.x/notifications
- Android design guide, notifications (official docs): "For apps that generate multiple notifications of the same type, Android offers notification grouping to avoid overwhelming users." Grouping is the platform's standard answer when an app sends many similar messages. https://developer.android.com/design/ui/mobile/guides/home-screen/notifications
- Nielsen Norman Group, push notification mistakes (guide): "Receiving many notifications in a short interval can overwhelm and irritate users, causing them to turn off notifications" This describes the sign that single messages are no longer enough. https://www.nngroup.com/articles/push-notification/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Sentry, a product that reports errors in software, 2015:** A burst of errors sent one email for each. Sentry now sends the first message at once and puts the following ones into a summary. Each project can set the shortest and the longest time between messages. "many users would like to reduce the number of notifications that they receive without resorting to disabling email notifications completely" **For you:** Send the first message at once and bundle only what follows, so people learn about a problem early and still get few emails. https://blog.sentry.io/notification-digests/
- **Slack, a chat product for companies, 2026:** Settings on desktop and phone had grown apart, and the same word meant different things. People who wanted fewer push messages also lost the marks inside the product. Slack separated what people hear about from how they hear it, and kept old choices working by translating them when they are read. "Issues with notifications are one of the top three drivers of Customer Experience tickets" **For you:** Clear settings reduce noise as much as fewer messages do; keep "what" and "how" as two separate settings from the start. https://slack.engineering/how-slack-rebuilt-notifications/
- **LinkedIn, a network for work contacts, 2015:** LinkedIn tested on small groups of members which emails to send and which to leave out. It counted clicks, visits, complaints and people who unsubscribed. Sending fewer emails of some types made people use the other emails more. "it has allowed LinkedIn to send 40 percent less email and reduce email complaints by half" **For you:** Count complaints and unsubscribes for each type of message and remove the weak ones; you do not need LinkedIn’s test system for that. https://engineering.linkedin.com/blog/2015/10/how-experimentation-helped-linkedin-improve-email-communication

Not found: A report by a small company with numbers before and after bundling.

## Patterns in it
- [Strategy](patterns/strategy.md): One decision step takes the event, the person's settings and their recent activity, and answers for each channel - now, later or not at all. Each channel has its own sender behind it.
- [Publish After Commit](patterns/publish-after-commit.md): Starts the notification work only after the event is saved, so nobody is told about something that was rolled back.
- [Task Queues](patterns/task-queues.md): Moves slow sending out of the user's request, into a separate queue or job for each channel.
- [Scheduled Jobs](patterns/scheduled-jobs.md): Keeps waiting notifications in the database with a due time, and sends everything due for one person together.
- [Pessimistic Locking](patterns/pessimistic-locking.md): Locks the rows of a due bundle, so that two workers do not build the same message.
- [Idempotent Operations](patterns/idempotent-operations.md): Keeps a record per person, event and channel, and checks it before sending, so a second trigger or a retry does not send again.
- [Retry](patterns/retry.md): Repeats a failed send of one message with a growing delay and a limit, without repeating the messages that already went out.
- [Transactional Email](patterns/transactional-email.md): Builds and sends the email, with a link to change the settings, and stops writing to addresses that bounce.
- [Push Notifications](patterns/push-notifications.md) (optional): Reaches phones and browsers, and forgets devices that no longer exist.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Sets an upper limit of emails per person and day, as protection when another rule fails.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the notification work in the same transaction as the event, for messages that must not be lost in a crash.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)

## How it fits together
Our summary, not evidence.
1. Save the event and the in-app notification, then start the notification work after the commit.
2. Keep security and account messages, such as a password reset, out of bundling, quiet times and daily limits.
3. Work out who is concerned. Leave out the author and people who muted the source.
4. For each person and channel, read their settings and decide - now, later or not at all. Record the reason for not sending. During a quiet time that the person set, choose "later" and use its end as the due time.
5. Send urgent items, such as a direct message, after a short wait or at once.
6. Save the rest with a due time. If the person already has a waiting bundle, add the item to it and keep its due time. Allow only one open bundle per person with a unique key, or two events at the same moment open two bundles.
7. When a bundle is due, lock its rows so that only one worker handles them.
8. Just before sending, check again. Drop items that were read or deleted, that the person may no longer see, or whose channel was turned off.
9. Group the remaining items by conversation and build one message from each group, or one for the whole bundle.
10. Hand each message to the sender of its channel as its own job. Save the jobs and mark exactly those items in one transaction. If the queue is outside the database, a crash between the two loses or repeats a message, so choose which one you accept.
11. Before handing over an email, check a daily limit per person. It protects people when a loop or an import creates thousands of events.
12. If a send fails, retry that one message. After the limit, stop and log it. The in-app notification is still there.

## What must stay true
- **A person is contacted only on channels they left turned on.** strategy. People get emails they turned off, because each feature checks the settings in its own way or forgets to.
- **Nobody is told about an event that was not saved.** An email links to a comment that does not exist.
- **One event leads to at most one message per person and channel when there is no crash in the middle of a send.** The same mention arrives twice, once when it was written and once when the person closed the tab.
- **Events in one conversation within the waiting time give one email.** Twenty short chat messages become twenty emails.
- **Waiting notifications survive a restart.** If waiting items are only in memory, a deployment loses them and people never hear about the messages from the minutes before it.
- **Something already read is not announced outside the app.** strategy. If the decision is not repeated just before sending, the phone buzzes for a reply that the person has just answered.
- **A failure for one person does not hold up or repeat messages for others.** If everybody shares one job, one broken message makes everybody else in the batch get the same email again and again.
- **A short outage of the mail server does not lose email.** retry. Messages sent during the outage never arrive.

## Tests worth having
- **Burst:** Create twenty events for one person in one conversation within the bundling time. Expect: One email that covers all twenty.
- **Read before sending:** Create an event, let the person read it in the app, then let the due time pass. Expect: No email or push is sent, and the reason is recorded.
- **Restart while waiting:** Create an event that waits for bundling and restart all workers before it is due. Expect: The message is sent once, at or soon after its due time.
- **Two triggers for one event:** Trigger the notification when the event happens and again when the person goes offline. Expect: One message per channel.
- **One bad item:** Make building the message fail for one person in a batch of ten. Expect: Nine people get one message each. The failure is logged and the nine are not sent again.
- **Setting changed while waiting:** Create a waiting email, then turn email off before it is due. Expect: Nothing is sent.
- **Mail server down:** Refuse connections from the sender for five minutes, then accept them. Expect: Waiting messages arrive after the outage, each one once.

## zulip/zulip
Open-source team chat organised by topics, written in Python and Django. License: Apache-2.0.

**Limits of this example:** Bundling is for email only. Push messages go out one by one, and the design document says a later push can update an earlier one. A bundle becomes one email per conversation, so a person active in five conversations can get five. The authors chose at most once - if building the emails for a person fails, the error is logged and the waiting rows are deleted anyway, so that bundle is lost. The bundling worker is not designed to run in several copies.

**Code and documents:**
- One function decides whether an event deserves an email. It returns the most important reason, or nothing if the person is active or no email setting applies. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/notification_data.py#L262-L289
- Push and email are decided separately, put on separate queues, and skipped if that channel was already used for the message. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/tornado/event_queue.py#L1053-L1082
- Each waiting email is a database row. New rows join the person's existing due time, and the length of the wait is a personal setting. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/worker/missedmessage_emails.py#L50-L103
- When the bundle is due, read and deleted messages are left out, and the rest are grouped by conversation. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/email_notifications.py#L712-L731
- Due rows are locked, an error for one person is caught, and exactly the rows that were picked up are deleted. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/worker/missedmessage_emails.py#L228-L275

**What the authors wrote** (the part after the quote is our reading):
- 2017-10-18 (commit): "they got a notification at message send time, and the missedmessage_hook would deliver it a second time" Two triggers existed, one when a message is sent and one when a person's connection expires. The fix passes along which channels were already used. https://github.com/zulip/zulip/commit/513b6d624f35
- 2021-07-07 (commit): "if the server were to go down we would lose those events" Waiting emails used to be kept in memory. They were moved to the database before people could choose a longer wait, because a longer wait would have lost more. https://github.com/zulip/zulip/commit/ebb4eab0f99d
- 2021-08-11 (commit): "This results in an increasing number of users being sent repeated emails about the same missed messages." One failing person blocked the whole batch from being marked as done. The authors state that the fix gives at most once, not at least once. https://github.com/zulip/zulip/commit/4d98b0552e53
- 2021-08-11 (commit): "so that the effect of changing the setting is immediate" A changed waiting time must also move the emails that already wait. We think this is easy to forget when the due time is stored. https://github.com/zulip/zulip/commit/17b8d5361225
- 2026-01-31 (commit): "ensuring that we delete exactly the set of events that were locked and processed" The worker now deletes by id instead of repeating a condition on time. The authors name clock differences as the kind of case they no longer have to think about. https://github.com/zulip/zulip/commit/f9994e959184

## discourse/discourse
Open-source discussion forum, written in Ruby on Rails. License: GPL-2.0.

**Limits of this example:** Emails are delayed but not bundled - each notification is its own job and can become its own email. A daily limit per person, 100 by default, is the outer protection. Password and sign-up emails are exempt from it. A separate activity summary goes to people who have been away. Only some types, such as likes and links, are merged, and only in the in-app list. The check for an earlier email about the same post happens before sending, and the log row is saved after sending. A failure between the two can therefore let a retry send again. Email jobs are queued in an after-commit callback, so a crash at that moment can lose the email but not the in-app notification.

**Code and documents:**
- While a person has "do not disturb" on, the notification is put aside in a table instead of being passed to the email code. https://github.com/discourse/discourse/blob/4338bb06331a/app/models/notification.rb#L284-L292
- The person's email setting is checked first. The job is then delayed, with a separate waiting time for private messages. https://github.com/discourse/discourse/blob/4338bb06331a/app/services/notification_emailer.rb#L80-L122
- When the job runs, it checks again and skips people who were seen recently or have read the post, unless they chose to always get email. The skip reason is recorded. https://github.com/discourse/discourse/blob/4338bb06331a/app/jobs/regular/user_email.rb#L149-L195
- Under a lock, no second email is built for a person and post that already have one in the log. https://github.com/discourse/discourse/blob/4338bb06331a/app/models/email_log.rb#L55-L65
- Past a set number, separate in-app notifications are replaced by one with a count. https://github.com/discourse/discourse/blob/4338bb06331a/app/services/notifications/consolidate_notifications.rb#L116-L147

**What the authors wrote** (the part after the quote is our reading):
- 2019-03-22 (commit): "prevent sending multiple summary emails due to Sidekiq delays" The commit gives no more detail. We read it as summary jobs piling up in a slow queue. The job now checks for itself when it runs, not only when it is queued. https://github.com/discourse/discourse/commit/399e937a38f4
- 2020-12-23 (pull request, closed without a merge on GitHub): "while actively navigating Meta I get push notifications for replies I already read and replied" A maintainer describes the problem from daily use and proposes the same delay that email had. This pull request was closed without being merged. https://github.com/discourse/discourse/pull/11574
- 2022-12-19 (pull request, merged): "users with active push subscriptions get push notifications regardless of their "presence" on the site" Two years later a time window was added. A person seen within it counts as active, and the push is held back. https://github.com/discourse/discourse/pull/19502
- 2024-08-13 (pull request, merged): "Previously only web push notifications would account for the delay" The window did not cover the phone app for more than a year. A rule for one channel must be applied on every path that sends to it. https://github.com/discourse/discourse/pull/28314
- 2024-08-20 (pull request, merged): "This conforms to the expectation users have that notifications are delivered close to immediately." The window for push went from 10 minutes to 1. In our view, email can wait longer than push, so each channel needs its own time. https://github.com/discourse/discourse/pull/28431

## mattermost/mattermost
Open-source team chat, with a server written in Go. License: AGPL-3.0 or commercial for the server source, Apache-2.0 for some folders.

**Limits of this example:** Waiting emails are kept in the memory of one process, so a restart loses them. The configuration check refuses email bundling in a cluster of servers. Bundling is off by default. If the person has opened any channel of the team since the bundle began, the whole bundle is dropped, even messages from channels they did not open. A push that the push service refuses is logged, and we found no retry in that code.

**Code and documents:**
- The email decision combines the general setting, the setting for the channel, muting and the person's current status. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/notification.go#L1214-L1246
- Push has its own rule. It respects "do not disturb" and lets people choose at which status they want a push. A refusal returns a named reason. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/notification_push.go#L782-L806
- The email joins a bundle unless the person chose immediate email. If the bundle cannot take it, it is sent alone instead of being dropped. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/notification_email.go#L220-L238
- The bundle waits for the person's chosen time, and is dropped if they were active in the meantime. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/email/email_batching.go#L188-L240
- A configuration with both a cluster and email bundling is rejected. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/public/model/config.go#L4694-L4696

**What the authors wrote** (the part after the quote is our reading):
- 2016-08-16 (commit): "Fully disabled email batching when clustering is enabled" The limit was there from the first version. The commit gives no reason. We think it follows from keeping the waiting emails in one process. https://github.com/mattermost/mattermost/commit/8203fd16ce33
- 2017-07-31 (pull request, merged): "we should consider improving synchronization between preference defaults set in the web app and on the server" The default wait became 15 minutes. The default was written down in two places, and the author warns that they can drift apart. https://github.com/mattermost/mattermost/pull/7036
- 2017-09-05 (pull request, merged): "that value is only updated if the user's status is set to `online`" Emails could be sent about messages people had already read, because the check used the wrong sign of activity. It now uses the time a channel was last viewed. https://github.com/mattermost/mattermost/pull/7342

## Lessons
- Keep waiting notifications in the database. Zulip moved them there because a crash lost up to two minutes of them. Mattermost keeps them in memory and cannot bundle in a cluster.
- Decide twice, once when the event happens and again just before sending. All three projects check for activity or reading after the wait.
- Decide what happens when a send may or may not have worked. Zulip chose to lose a message rather than repeat it. We add that this is easier to accept when the event is also visible in the app.
- Give each channel its own waiting time. Discourse shortened the window for push to one minute and kept ten for ordinary email.
- Handle each person's messages on their own. In Zulip, one failure made other people get the same email repeatedly.

## What this does not show
The advice on handing over in one transaction is our own, and so are the failure tests. No example measures whether people read more or complain less after bundling. We read the code and did not run it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/notify-people-without-flooding-them/
