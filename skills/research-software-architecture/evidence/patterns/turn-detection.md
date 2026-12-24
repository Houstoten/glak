# Turn Detection

Decide when a person who speaks has finished and wants an answer, so that an assistant neither cuts them off in a pause nor makes them wait after every sentence.

Also called: End-of-Turn Detection, Endpointing, End-of-Utterance Detection

## Seen in these pages
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Decides when the person has finished, so that the answer is quick but does not cut off a pause in a sentence.

## In a real project: livekit/agents
LiveKit Agents, a framework in Python for voice assistants in calls, browsers and apps.

- What it does: A model gives the probability that the person has finished. A low value does not stop the turn from ending, it only selects the longer of two waits.
- Limits: The waits are defaults of the authors for general conversation, 0.5 and 3 seconds in the setting that we link. Test them with your own users and languages.
- If the probability is below the limit for the language, the longest wait is used. Otherwise the shortest wait stays. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/audio_recognition.py#L1829-L1835
- The wait for the model has a limit too. Without an answer, the turn goes on to its end. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/audio_recognition.py#L1811-L1817
- The wait is counted from the last speech that was heard. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/turn.py#L143-L148
- 2026-10-27 (pull request, merged): "A failed local turn-detector prediction resolved 0.0, so the turn waited for the maximum endpointing delay." A failure looked like "not finished" and made the assistant slow. Decide on purpose what a missing answer means. https://github.com/livekit/agents/pull/8171
- 2026-10-11 (pull request, merged): "represent separate turns rather than mid-turn hesitation" An option learns the short wait from the pauses of the speaker. One very long silence had made it too slow for the rest of the call, so such pauses are now ignored. https://github.com/livekit/agents/pull/7750

## In a real project: home-assistant/core
Home Assistant, open-source home automation. Its Assist feature answers short spoken commands.

- What it does: It does without a turn model. In the part that we link, a command ends after a fixed silence, with a minimum length and a maximum time.
- Limits: This fits "turn on the light". A person who stops to think is cut off, and long requests meet the maximum time.
- Three plain numbers replace the model. They are the minimum length, the silence and the longest command. https://github.com/home-assistant/core/blob/fbfbe487f2be/homeassistant/components/assist_pipeline/vad.py#L77-L84
- The command ends when both the silence and the minimum length have passed. https://github.com/home-assistant/core/blob/fbfbe487f2be/homeassistant/components/assist_pipeline/vad.py#L176-L187
- 2024-08-22 (pull request, merged): "Avoids cutting off commands too early if speech is detected at the beginning." Silence alone ended some commands too early. For short commands, a minimum length was enough as a repair. https://github.com/home-assistant/core/pull/124447
- 2026-11-19 (issue): "any spoken command longer than 15 seconds is silently truncated" A user's report. A maximum time is needed, but the person should learn that it was reached. https://github.com/home-assistant/core/issues/193459

## Problem
A program that listens gets sound without an "enter" key. The common rule is to wait for some silence. With a short wait, the program answers while the person is still thinking: "my number is four seven ... nine one". With a long wait, every answer comes late, also after a clear question.

## How it works
Use two steps. First, voice activity detection (VAD) marks when there is speech and when there is none. It knows nothing about meaning. Second, at each pause, ask whether the person sounds finished. A small model scores the last seconds of sound, the words, or both. The score does not end the turn by itself. It chooses how long to wait: a short wait if the person seems finished, a long one if not. If new speech starts during the wait, the turn goes on.

## Fits when
- An assistant holds a free conversation without a button
- People are cut off when they think, or complain about slow answers, and one silence limit cannot repair both

## Leave it out when
- A button can mark the start and end. Push to talk needs no guess and works in noise
- Commands are short and fixed. A plain silence limit with a maximum time is easier and often enough
- The speech model or hosted service that you use already detects turns. Set its options, and do not run a second detector against it
- A recording is processed later. Split it at pauses, because nobody is waiting for an answer

## Costs
- A model adds computing time, and it can be weak in some languages, accents or on telephone sound
- Some mistakes remain. The rest of the system must survive a turn that was ended too early

## Instead of it
- [Debounce](debounce.md): Waiting for a fixed silence is the same idea as debounce. It is enough when requests are short and nobody stops to think.

## Needs
- [Timeout](timeout.md): Without a longest wait, one wrong score or a lost answer from the model leaves the person in silence.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Conversation History Management](conversation-history-management.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Tool Use (Function Calling)](tool-use.md), [Streaming Pipeline](streaming-pipeline.md), [Bounded Queue](bounded-queue.md)
