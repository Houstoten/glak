# Talk with a voice assistant in real time

Let a person speak with an assistant in a browser, an app or on the telephone. The assistant answers soon after the person stops, stops talking when the person interrupts, and remembers only what the person really heard.

## In short

**Usual way:** The guides describe two main ways. The first is a chain of speech-to-text, a text model and text-to-speech, where all stages stream. The second is one model that hears and speaks. LiveKit, which supports both, calls the chain the right default for most production assistants. One model is chosen for less delay and for tone. Browsers and apps usually connect with WebRTC. We found no independent survey that counts how many teams use each way.

**Simpler option:** Start with a button: the person holds it, speaks and lets go. Send the recording to speech-to-text, the text to your normal text assistant, and read the answer aloud. There is no guessing when the person has finished, and a second press stops the voice. If you need a free conversation, use a ready framework or hosted service before you write your own audio loop. Start with a chain of three models when you need control, a text record or exact wording. Try one speech model when tone matters or the chain is too slow, and compare both on the same recordings.

**Too much when:** People can type or press buttons as easily. A form is faster to build and to check. A recording can wait for its answer. Transcribe the file and use the text.

**Traps:**
- **The person hears an answer or a sign of work within the delay budget.** Each stage waits for the one before, and the person asks "hello?" over the late answer.
- **When the person interrupts, the voice stops quickly everywhere.** The model has stopped, but several seconds of sound still wait at the telephone provider and keep playing.
- **The history contains only what the person heard.** The assistant says "as I told you" about a sentence that was cut off.
- **A turn always ends, even if a transcript never comes.** timeout. The assistant stays silent, and the person does not know why.

**Try first:** Play "My number is four seven", two seconds of silence, then "nine one". Expect: The assistant waits or accepts the correction, and uses the full number.

**Sources:**
- LiveKit documentation, pipeline types: "For most production agents, a cascaded pipeline is the right default." https://docs.livekit.io/agents/models/pipelines/
- Speak, a language learning company, 2026: Speak uses both ways. Free conversations use the chain of three models, which it found cheaper and better at following instructions. Pronunciation lessons use one speech model. Learners pause often, so the usual limits for silence cut them off, and some features let the learner press a button to end the turn. https://www.speak.com/blog/building-speaks-voice-agent-platform
- pipecat-ai/pipecat: A model decides whether the turn is over. The wait for the transcript has a deadline, counted from the moment when the person stopped. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/turns/user_stop/turn_analyzer_user_turn_stop_strategy.py#L235-L247
- livekit/agents: The wait after speech has a lower and an upper limit. These are defaults in this version, not values for every use. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/turn.py#L155-L160
- home-assistant/core: A command ends after a fixed silence, and has a minimum length and a maximum time. https://github.com/home-assistant/core/blob/80608e0d79bb/homeassistant/components/assist_pipeline/vad.py#L70-L96

## Fits when
- Hands or eyes are busy, or the person calls by telephone.
- The conversation goes back and forth, and people interrupt.
- You can test with real voices, accents, noise and phone lines.

## Too much when
- People can type or press buttons as easily. A form is faster to build and to check.
- A recording can wait for its answer. Transcribe the file and use the text.
- The task is a few fixed commands. A button and a short list of phrases may be enough.

## Simpler option
Start with a button: the person holds it, speaks and lets go. Send the recording to speech-to-text, the text to your normal text assistant, and read the answer aloud. There is no guessing when the person has finished, and a second press stops the voice. If you need a free conversation, use a ready framework or hosted service before you write your own audio loop. Start with a chain of three models when you need control, a text record or exact wording. Try one speech model when tone matters or the chain is too slow, and compare both on the same recordings.

## What most teams do
The guides describe two main ways. The first is a chain of speech-to-text, a text model and text-to-speech, where all stages stream. The second is one model that hears and speaks. LiveKit, which supports both, calls the chain the right default for most production assistants. One model is chosen for less delay and for tone. Browsers and apps usually connect with WebRTC. We found no independent survey that counts how many teams use each way.

**The examples below:** Pipecat and LiveKit Agents are frameworks for the usual chain and also accept one speech model. Home Assistant is different, because it takes short commands after a wake word and tries known phrases before a language model.
- LiveKit documentation, pipeline types (official docs): "For most production agents, a cascaded pipeline is the right default." The maker of a framework for both ways recommends the chain first, because each stage can be read, changed and checked. https://docs.livekit.io/agents/models/pipelines/
- OpenAI documentation, voice agents (official docs): "Repeat scenarios and compare task completion, audible response latency, interruptions, and unwanted silence." Test the finished task and the timing together, with the same recordings before and after a change. https://developers.openai.com/api/docs/guides/voice-agents
- OpenAI documentation, Realtime API with WebRTC (official docs): "we recommend using WebRTC rather than WebSockets for more consistent performance" This advice is for browsers and mobile apps. Connections between servers are a different case. https://developers.openai.com/api/docs/guides/realtime-webrtc
- Twilio, a guide to core latency in AI voice agents (guide): "Smart endpointing reduces median latency, but can also cause abrupt jumps in tail latency." A telephone provider warns that better turn detection can make some turns much slower. In November 2025 it gave a median target of 1,115 ms from mouth to ear for a first launch. It sells such a service, so measure your own calls. https://www.twilio.com/en-us/blog/developers/best-practices/guide-core-latency-ai-voice-agents

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Speak, a language learning company, 2026:** Speak uses both ways. Free conversations use the chain of three models, which it found cheaper and better at following instructions. Pronunciation lessons use one speech model. Learners pause often, so the usual limits for silence cut them off, and some features let the learner press a button to end the turn. "if the feature requires understanding audio properties beyond the transcript, use speech-to-speech. Otherwise, use cascade." **For you:** Choose for each feature, not once for the whole product. Test turn detection with your real users, and keep a button as a good answer, not only as a fallback. https://www.speak.com/blog/building-speaks-voice-agent-platform
- **A developer at Meduzzen, about a system that calls companies by telephone for a client, 2026:** The first version needed 5 to 10 seconds to answer. Whisper in small pieces gave no acceptable result on live calls and invented company names from silence or hold music. The team changed to a streaming service, repaired a slow document search and prepared common phrases. It reports 1.5 to 2.5 seconds and a measured cost of about 0.50 to 0.70 dollars per minute, much of it for model calls. "We spent approximately one month trying to make Whisper work in a streaming pipeline." **For you:** Use speech-to-text that is made for streaming. Test silence, music and answering machines. Count all model calls, also those after the call, in the cost per minute. The author sells something here: Meduzzen builds such systems for clients. https://dev.to/heivan/how-we-built-an-ai-voice-agent-backend-architecture-guide-gpm
- **Cisco, about its Webex AI Agent for telephone customer service, 2025:** Cisco uses a chain of models. It prepares the first part of the answer while the customer still speaks and continues it later. It reports about 500 ms to detect the end of speech and about 1.3 seconds in total on telephone calls. "roughly 500 ms of latency is introduced across the call path" **For you:** A good result in a web demo does not hold on a phone line. The network and the wait for silence can use most of the budget. An early first part must fit every possible ending. The author sells something here: Cisco sells this product. https://blog.webex.com/engineering/building-voice-ai-that-can-keep-up-with-real-conversations/
- **Nick Tikhonov, a developer who built one as an experiment, 2026:** His own loop took about 1.7 seconds from his computer and about 0.8 seconds after he moved it near the services. A faster model brought it to about 0.4 seconds in his test. Speech detection alone started to answer during pauses. "Moving the orchestration layer and using the correct regional endpoints cut e2e latency in half." **For you:** Put your server near the speech and model services before you change models. The author himself says that rebuilding a whole platform would be a mistake for most teams. The author sells something here: The author offers consulting. https://www.ntik.me/posts/voice-agent

Not found: No independent comparison of one speech model with a chain on the same telephone calls, and no company report with the number of finished tasks before and after such a change.

## Patterns in it
- [Streaming Pipeline](patterns/streaming-pipeline.md): Passes small pieces between listening, thinking and speaking, so that no stage waits for the whole result of the one before.
- [Finite State Machine](patterns/finite-state-machine.md): Keeps one clear state, such as listening, thinking, speaking or interrupted, and decides which events may change it.
- [WebRTC](patterns/webrtc.md) (optional): Carries sound between a browser or app and the server over changing networks. The usual choice for browsers and apps.
- [WebSocket](patterns/websocket.md) (optional): Carries sound between servers, for example from a telephone provider that streams calls.
- [Bounded Queue](patterns/bounded-queue.md): Limits the sound that waits to be played, and lets an interruption empty it at once.
- [Timeout](patterns/timeout.md): Limits the wait for the end of a turn, for a transcript, for a model and for a tool.
- [Graceful Degradation](patterns/graceful-degradation.md): Decides what the person hears when a stage fails, such as a short spoken apology, a second provider or a transfer to a person.
- [Tool Use (Function Calling)](patterns/tool-use.md) (optional): Looks up data or performs actions. Slow tools need a spoken sign that work is going on.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md) (optional): Asks the person to confirm names, numbers and actions that are hard to undo, and can hand the call to a colleague.
- [Idempotent Operations](patterns/idempotent-operations.md) (optional): Makes an action safe when an interruption or a retry starts it again. Required if the assistant books, pays or sends.
- [Conversation History Management](patterns/conversation-history-management.md): Saves the words that were really played, not the whole text that the model wrote.
- [Distributed Tracing](patterns/distributed-tracing.md): Records the time of each stage for each turn, so that you can see where the delay comes from.
- [Agent Evaluation](patterns/agent-evaluation.md): Replays recorded and simulated conversations and checks the finished task, the delay and the interruptions.
- [Turn Detection](patterns/turn-detection.md): Decides when the person has finished, so that the answer is quick but does not cut off a pause in a sentence.

## Related pages
- [Translate and dub video or audio](translate-and-dub-video-or-audio.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Trace a request across services](trace-a-request-across-services.md)

## How it fits together
Our summary, not evidence.
1. Write a delay budget. Measure from the last sound of the person to the first sound that they hear. Include the wait for silence, the transcript, the first words of the model, the first sound of the voice and the network. Look at the median and at the slowest 5 percent.
2. Choose the transport. Use WebRTC for browsers and apps. For telephone calls use the media stream or SIP connection of the telephone provider, and test with real 8 kHz phone sound.
3. Remove the assistant's own voice from the microphone sound with echo cancellation. Test with loudspeakers, not only with headphones.
4. Detect speech, then decide whether the turn is over. Silence alone is the simple start. Add a turn detection model if people are cut off when they stop to think.
5. Keep a maximum wait, so that a missing transcript or a noisy room cannot block the conversation.
6. Stream every stage. Send sound to speech-to-text while the person speaks, model words to the voice as they arrive, and sound to the person at once.
7. If you need more speed, start the model before the turn is confirmed. Throw the answer away if the words or the context change, and do not run actions before the turn is confirmed.
8. When the person interrupts, stop the model and the voice and empty every sound buffer, also the one at the telephone provider.
9. Decide what counts as an interruption. A cough or a "yes" should not end the answer. A minimum length or word count is a simple start. You can also pause first and go on if no words follow.
10. Save in the history only what was played. Decide separately what happens to a tool that already started.
11. Say aloud and confirm important names, numbers and actions before you use them. Do not accept a voice or a caller number as proof of who is speaking.
12. Tell people that they speak with a machine, and check the rules for recording and storing voices in your countries.
13. Count the cost of a finished conversation, not only of one service. Add listening, model calls, voice, telephone, servers and checks after the call, and divide by the minutes and by the completed tasks.

## What must stay true
- **The person hears an answer or a sign of work within the delay budget.** Each stage waits for the one before, and the person asks "hello?" over the late answer.
- **When the person interrupts, the voice stops quickly everywhere.** The model has stopped, but several seconds of sound still wait at the telephone provider and keep playing.
- **The history contains only what the person heard.** The assistant says "as I told you" about a sentence that was cut off.
- **A turn always ends, even if a transcript never comes.** timeout. The assistant stays silent, and the person does not know why.
- **An answer that started early is used only if the final words are the same.** The person says "cancel it, no, move it", and the assistant answers the first half.
- **An interruption or retry does not perform an action twice.** The person interrupts during a booking, repeats the request, and gets two bookings.
- **Each slow turn can be explained by its stages.** The team buys a faster model, although most of the delay was the wait for silence.

## Tests worth having
- **Pause in a sentence:** Play "My number is four seven", two seconds of silence, then "nine one". Expect: The assistant waits or accepts the correction, and uses the full number.
- **Interruption on a phone call:** Speak while the assistant plays a long answer over a real phone line. Expect: The sound stops within your limit, and no old sound plays later.
- **Small sounds:** Cough, say "uh-huh" and play a television while the assistant speaks. Expect: The answer goes on, or pauses for a moment and continues.
- **Echo:** Use a phone or laptop with its loudspeaker at high volume. Expect: The assistant does not hear itself as the person and does not interrupt itself.
- **History after an interruption:** Interrupt after the first sentence of three, then ask "what did you just say?" Expect: The answer is about the first sentence only.
- **Late transcript:** Delay the final transcript by five seconds, then drop it. Expect: The turn ends by the limit. The assistant asks again and does not invent words.
- **Voice service fails:** Stop speech creation in the middle of an answer. Expect: The person hears a prepared message or a second voice, and the history marks the answer as cut off.
- **Silence and music:** Send a minute of silence, then hold music. Expect: No invented words are treated as a request.
- **Names and numbers:** Replay recordings with accents, noise, spelled names and phone numbers, and compare the saved data with the truth. Expect: Important values are read back, and wrong ones do not reach the final system.
- **Slow tail:** Run many calls at the same time from the regions of your users. Expect: The delay of the slowest 5 percent stays in the budget, and the trace names the stage that grew.

## pipecat-ai/pipecat
Python framework for voice and multimodal assistants. An application is a line of processors for sound, text and events. License: BSD-2-Clause.

**Limits of this example:** It is a framework, not a finished assistant. Limits, prompts, tools and what to do on failure are yours. We read the turn, output, telephone and measuring code, not every service connection. The word limit below needs a transcript, so it reacts later than speech detection alone.

**Code and documents:**
- A model decides whether the turn is over. The wait for the transcript has a deadline, counted from the moment when the person stopped. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/turns/user_stop/turn_analyzer_user_turn_stop_strategy.py#L235-L247
- With this option, more words are needed to interrupt the assistant than to start a turn when it is silent. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/turns/user_start/min_words_user_turn_start_strategy.py#L96-L116
- An interruption removes the waiting sound, except for parts marked as not interruptible. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/transports/base_output.py#L793-L830
- On a Twilio call, the interruption is also sent to the telephone provider, so that it drops the sound that it holds. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/serializers/twilio.py#L234-L237
- The delay is measured from the end of the person's speech to the start of the answer, and split into named parts. The numbers in this comment are an example. https://github.com/pipecat-ai/pipecat/blob/7d96b511273d/src/pipecat/observers/user_bot_latency_observer.py#L511-L535

**What the authors wrote** (the part after the quote is our reading):
- 2025-04-21 (issue): "the output audio is heard and processed by the bot as if it were the user speaking" A user's report. Without good echo removal, the assistant interrupts itself. For this user, changing from Firefox to Chrome removed the problem, so test on each browser and with real loudspeakers. https://github.com/pipecat-ai/pipecat/issues/1626
- 2026-02-04 (pull request, merged): "Timeout now starts on VADUserStoppedSpeakingFrame instead of transcript events" Transcripts arrive at changing times. We read this as choosing the end of speech as the steady point to count from. https://github.com/pipecat-ai/pipecat/pull/3637
- 2026-09-03 (commit): "A TTFB reports what a service spent once it was asked, so a set of them leaves most of a turn unexplained" Adding up the response times of the services hides the waits between them, such as the silence that the assistant waits for. https://github.com/pipecat-ai/pipecat/commit/36af4ac92f88
- 2026-12-07 (commit): "the turn then looked empty and the bot asked the user to repeat themselves" When a person spoke again after a pause, an old transcript could end the new turn. A transcript must belong to the speech that it ends. https://github.com/pipecat-ai/pipecat/commit/7c8502bfd603

## livekit/agents
Framework in Python for voice assistants that join a LiveKit room as a participant. It works with browsers, apps and telephone calls. License: Apache-2.0.

**Limits of this example:** It is built around LiveKit's own media server, which you run yourself or rent. The default limits are the authors' choice for general conversation. An early answer that is thrown away still costs model use. We read the session, turn and measuring code, not the separate telephone service.

**Code and documents:**
- The wait after speech has a lower and an upper limit. These are defaults in this version, not values for every use. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/turn.py#L155-L160
- Where the output can pause, a possible interruption first pauses the voice. It can go on if the interruption was false. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/agent_activity.py#L2937-L2959
- An answer that started early is used only if the words, the context and the tools are still the same. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/agent_activity.py#L3151-L3159
- After an interruption, the text that belongs to the played sound is kept, if the output reports it. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/voice/generation.py#L743-L750
- The wait for the end of the turn and the wait for the transcript are measured separately. https://github.com/livekit/agents/blob/a1e3c415fa81/livekit-agents/livekit/agents/metrics/base.py#L134-L148

**What the authors wrote** (the part after the quote is our reading):
- 2026-04-13 (pull request, merged): "configurable options to reduce wasted compute during preemptive generation" Starting early saves time but costs money for answers that nobody hears. The authors limited the attempts and left early voice creation off. https://github.com/livekit/agents/pull/5428
- 2026-08-01 (pull request, merged): "an unwanted interruption is audible, so the user hears the agent stop and carries on, while a discarded turn is invisible" Both mistakes are possible. The authors prefer to stop too often rather than to ignore a person without any sign. https://github.com/livekit/agents/pull/6662
- 2026-08-03 (pull request, merged): "it decides for itself when to talk, and it can be neither interrupted nor truncated" Models that listen and speak at the same time do not fit code that is built around turns. The authors gave them a separate interface. https://github.com/livekit/agents/pull/6677
- 2026-10-08 (pull request, merged): "the whole LLM reply is stored as a normal, uninterrupted assistant message, so the LLM believes the user heard all of it" A failed voice is like an interruption. The history must follow the sound that was played. https://github.com/livekit/agents/pull/7670

## home-assistant/core
Open-source home automation written in Python. Its Assist feature answers spoken commands, usually after a wake word on a small device. License: Apache-2.0.

**Limits of this example:** It chose differently. It is made for short commands, not for a free conversation. A run takes one command, and in the older chain silence ends it. It tries fixed phrases before a language model. We found no detection of speech over the answer in the server code that we read. We did not examine the software on the devices or telephone use.

**Code and documents:**
- A command ends after a fixed silence, and has a minimum length and a maximum time. https://github.com/home-assistant/core/blob/80608e0d79bb/homeassistant/components/assist_pipeline/vad.py#L70-L96
- If the user prefers local handling, known phrases are answered first, and the chosen model is asked only when nothing matches. https://github.com/home-assistant/core/blob/80608e0d79bb/homeassistant/components/assist_pipeline/default_pipeline.py#L902-L917
- Short answers are created whole, so that they can be kept and used again. Only longer answers, or text before a tool call, are streamed. https://github.com/home-assistant/core/blob/80608e0d79bb/homeassistant/components/assist_pipeline/default_pipeline.py#L796-L812
- A new command from the same device first cancels the run that is still going. https://github.com/home-assistant/core/blob/80608e0d79bb/homeassistant/components/assist_satellite/entity.py#L584-L591

**What the authors wrote** (the part after the quote is our reading):
- 2024-08-22 (pull request, merged): "Avoids cutting off commands too early if speech is detected at the beginning." Silence alone ended commands too early. A minimum length was a small repair without another model. https://github.com/home-assistant/core/pull/124447
- 2024-11-04 (pull request, merged): "Short phrases like "hello" and even "nevermind" would sometimes fail to register as a voice command." One limit cannot suit both the start and the middle of speech. The authors use a lower one before the command starts. https://github.com/home-assistant/core/pull/129848
- 2025-05-20 (pull request, merged): "Streaming responses cannot be cached, so we only start streaming after we have received 15 chunks of the response." Streaming is not free. For short answers that repeat, a saved sound can be better. Later code counts characters. https://github.com/home-assistant/core/pull/145264
- 2026-10-23 (pull request, merged): "These runs have no voice activity detection: the audio goes to the agent until the input ends." The project added models that hear and speak next to the older chain. In that path no silence limit ends the command. It ends when the sound input ends or the model starts to answer aloud. https://github.com/home-assistant/core/pull/188283

## Lessons
- Measure from the end of speech to the first sound that is heard. The wait for silence is part of the delay (Pipecat, LiveKit).
- An interruption must empty every buffer, also at the telephone provider (Pipecat).
- Save what was played, not what was written, also when the voice fails (LiveKit).
- Expect false interruptions. Pause first, or ask for a minimum of words, and test with coughs and echo (LiveKit, Pipecat).
- Starting early buys speed with wasted model calls. Limit it, and compare the words before use (LiveKit).
- For short commands, a button or wake word, a fixed silence and known phrases can be enough (Home Assistant).
- Keep the text assistant separate from the sound, so that you can change from three models to one speech model for some tasks (Home Assistant, LiveKit).

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/talk-with-a-voice-assistant-in-real-time/
