# Speaker Diarization

Find out who spoke when in a recording with several voices, so that each sentence of a transcript or a translation belongs to the right speaker.

Also called: Who Spoke When, Speaker Labelling, Speaker Segmentation and Clustering

## Seen in these pages
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Tells which person speaks each line, so that subtitles and new voices belong to the right speaker.

## In a real project: m-bain/whisperX
WhisperX, a Python tool that turns recordings into text with the time of each word.

- What it does: An optional step finds the speaker turns with a pyannote model. Each word and each segment then gets the speaker with the most shared time.
- Limits: The authors list overlapping speech and the quality of diarization as weak points. The label in the result does not show how sure it is.
- The shared time is added up for each speaker, and the largest sum wins. Taking the nearest speaker for a gap is an option that is off by default. https://github.com/m-bain/whisperX/blob/46a4714dd56f/whisperx/diarize.py#L235-L246
- The README names the limits openly. Some words, such as numbers, also get no time. https://github.com/m-bain/whisperX/blob/46a4714dd56f/README.md#L248-L252
- 2026-12-10 (pull request, still open): "can choose a distant short turn over a nearby long turn" The change was still open when we looked. "Nearest" is measured to the middle of a turn. Even the simple step after the model can put words in the wrong mouth. https://github.com/m-bain/whisperX/pull/1524
- 2026-07-01 (pull request, still open): "which means overlap information and exclusive diarization are discarded" Also still open. The model can tell where two people speak at once, but each word in the result still gets only one speaker. https://github.com/m-bain/whisperX/pull/1447

## In a real project: jitsi/jigasi
Jigasi, the part of the Jitsi video call system that connects telephones and writes transcripts. It is written in Java.

- What it does: It does not need diarization. The sound of each person arrives as an own stream, and each stream is transcribed separately under the name from the call.
- Limits: This works only while the streams are separate. Two people at one microphone still count as one participant.
- The number of the sound stream (SSRC) leads directly to the participant. https://github.com/jitsi/jigasi/blob/4ae62c5226bc/src/main/java/org/jitsi/jigasi/transcription/Transcriber.java#L713-L725
- Each participant has an own buffer and an own transcription. https://github.com/jitsi/jigasi/blob/4ae62c5226bc/src/main/java/org/jitsi/jigasi/transcription/Participant.java#L34-L43
- 2026-03-31 (issue): "This suggests that Jigasi already knows the participant-to-display-name mapping internally" A user wanted names in live captions too. The names were known from the call, so no model was needed. A maintainer pointed to an existing plugin that passes them on, and the issue was closed. https://github.com/jitsi/jigasi/issues/632

## Problem
Speech recognition gives words and times, but not who said them. For an interview, a meeting or a film, a text without speakers is hard to read, and a dub gives every person the same voice. Guessing from the text fails when two people use short sentences. Splitting at pauses fails too, because people answer without a pause and talk at the same time.

## How it works
Run a separate step on the sound. It finds the parts with speech, compares how the voices sound, and groups parts that seem to come from one person. The result is a list of turns: start, end and a label such as S1 or S2. Then give each word the speaker whose turns cover most of it. Mark words with two speakers or none, and do not guess. The labels are not names. S1 in one file has nothing to do with S1 in another file, and only a person or other data can say who S1 is. Diarization is therefore not speaker recognition, which compares a voice with stored voices of known people.

## Fits when
- Several people speak in one recording, and it matters who said what
- Speakers need separate treatment later, such as a voice for each person in a dub

## Leave it out when
- Each person has an own microphone, call leg or track. Use the track as the speaker, which is exact and free
- The meeting service already reports who is speaking. Save those events together with the sound
- There is one speaker, or nobody needs the names. The step only adds errors
- You must prove who a person is. Labels are guesses about similar sound, not an identity check

## Costs
- Mistakes are normal with similar voices, noise, far microphones and people who speak at once
- One more model to run, with its own licence, computing time and memory
- Voices are personal data. Stored voice patterns can fall under strict privacy rules

## Often used together in the pages
[Agent Cost Budgeting](agent-cost-budgeting.md), [Agent Evaluation](agent-evaluation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Prompt Chaining](prompt-chaining.md), [Structured Output](structured-output.md), [Graceful Degradation](graceful-degradation.md)
