# Resumable Event Stream

Number events and keep recent ones, so that a client returning after a lost connection gets exactly what it missed or is told to load the full state again.

Also called: Stream Recovery, Session Resume, Replay From Last Event

## Problem
Browsers lose connections whenever a laptop sleeps, a network changes or a server restarts. Events sent meanwhile are gone, and new ones arrive as if nothing had happened, so the user does not know that some are missing. A successful write does not help: data accepted by the socket may never have reached the browser.

## How it works
Give each stream an id and number its events without gaps. Put each event in a limited buffer before sending it, and keep it after sending. The client remembers the last number it applied, and returns with the stream id and that number. The server answers in one of two ways only: it sends every later event in order and continues live, or it says that it cannot resume. It never sends part of the missing events without saying so. After a refusal the client loads the full state (snapshot-then-subscribe) and gets a new stream id. While connected, the client reconnects if a number is missing.

## Fits when
- Clients hold state that events change step by step
- Full state is expensive to load, or many clients reconnect after each deployment
- A long response, such as generated text, should survive a short network loss

## Leave it out when
- Loading the full state is cheap; load it after every reconnect and keep no buffer
- Only the latest value matters, as with a price or progress bar; send the current value on connect
- Every event must be kept for days or processed exactly in order by a service; use a durable log with consumer offsets

## Costs
- Buffers must be limited, expired and cleaned up
- An event that never reached the stream gets no number, so its loss cannot be seen
