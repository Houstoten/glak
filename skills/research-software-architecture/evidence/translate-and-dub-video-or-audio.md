# Translate and dub video or audio

Turn a recording into another language as subtitles or as new speech. Keep the meaning, the speakers, the timing and the background sound, show which lines need a person, and continue a long job after a failure.

## In short

**Usual way:** The usual order is to transcribe, translate, create speech and put it back over the background. Ready services such as Azure video translation and ElevenLabs do these steps in one product. Azure also lets a person correct the text before the final video. Subtitles are the simpler result of the same first steps. We found no independent survey that counts how many teams dub, use subtitles only, or build this themselves.

**Simpler option:** Make subtitles first. Transcribe the recording, correct the text, translate it, check the reading speed, and offer the file next to the video. This keeps the original voices and needs no voice rights. If people need sound, add one neutral ready-made voice over the original turned down. Clone voices and separate the background only when that is not good enough. For a few videos, a hosted dubbing service costs less than building this.

**Too much when:** Viewers are happy to read. Translated subtitles are cheaper, faster and easier to correct. The recording is a drama, a song or an advertisement where acting matters. Use actors and professional translators.

**Traps:**
- **Every line has one translation at the right time.** The model joins two lines, and from there each line is spoken one place too early.
- **A restart does not repeat finished work or use old work for changed text.** checkpointing. A crash near the end of a long video costs all the speech again.
- **A saved line is used only if everything that shapes its sound is the same.** The user changes the voice, but some lines still have the old one.
- **Text is checked before it becomes speech.** A wrong name in the transcript is translated, spoken and shown in the subtitles.

**Try first:** Dub a fast English talk into German, or another language that needs more syllables. Expect: Long lines are shortened or marked. No line is faster than your limit, and no words disappear without a sign.

**Sources:**
- Microsoft Learn, video translation overview: "Allows for human intervention to review and edit the translated content" https://learn.microsoft.com/en-us/azure/ai-services/speech-service/video-translation-overview
- Descript, a video editor, in a customer story published by OpenAI, 2026: The first version translated for meaning and repaired the timing later. Only 40 to 60 percent of the pieces had a natural speed. The new version gives the model a target number of syllables for each piece. Descript reports 73 to 83 percent, and accepted a slightly lower limit for meaning than in subtitles. In its listening tests, up to 10 percent slower or 20 percent faster still sounded natural. https://openai.com/index/descript/
- Huanshere/VideoLingo: Each block must come back with the same numbered lines, or it is translated again. After three failures the step stops. https://github.com/Huanshere/VideoLingo/blob/7c658ff8ba17/core/translate_lines.py#L28-L44
- debpalash/VoiceStudio: The new speech is transcribed again and compared with the text that it should say. Lines that differ are marked. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/services/dub_qc.py#L137-L155
- SubtitleEdit/subtitleedit: The guide tells people to check the text first and to keep the translation short. https://github.com/SubtitleEdit/subtitleedit/blob/be1250fa2fa6/docs/features/translate-speech.md#L30-L37

## Fits when
- You have talks, courses, interviews or product videos that people need in other languages.
- There are too many recordings to make each one by hand in a studio.
- Somebody who knows the target language can check at least the important parts.

## Too much when
- Viewers are happy to read. Translated subtitles are cheaper, faster and easier to correct.
- The recording is a drama, a song or an advertisement where acting matters. Use actors and professional translators.
- It is one short video. A subtitle editor or a hosted service is enough.

## Simpler option
Make subtitles first. Transcribe the recording, correct the text, translate it, check the reading speed, and offer the file next to the video. This keeps the original voices and needs no voice rights. If people need sound, add one neutral ready-made voice over the original turned down. Clone voices and separate the background only when that is not good enough. For a few videos, a hosted dubbing service costs less than building this.

## What most teams do
The usual order is to transcribe, translate, create speech and put it back over the background. Ready services such as Azure video translation and ElevenLabs do these steps in one product. Azure also lets a person correct the text before the final video. Subtitles are the simpler result of the same first steps. We found no independent survey that counts how many teams dub, use subtitles only, or build this themselves.

**The examples below:** VideoLingo and VoiceStudio follow the usual order from transcription to a dubbed video. Subtitle Edit is different, because a person edits the subtitle file and speech is an extra step.
- Microsoft Learn, video translation overview (official docs): "Allows for human intervention to review and edit the translated content" A large provider includes correction by a person, and a corrected subtitle file can be used for the next run. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/video-translation-overview
- Microsoft Learn, personal voice overview (official docs): "it's required that every voice be created with explicit consent from the user" To copy a voice there, you must upload a recorded statement by the speaker. https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview
- ElevenLabs documentation, dubbing (official docs): "Dubbed video is a high-quality preview, not a production master." For the final video, the provider advises you to download only the sound and put it on your original file. https://elevenlabs.io/docs/overview/capabilities/dubbing
- Dubbing in Practice: A Large Scale Study of Human Localization (study): "arguing for the importance of vocal naturalness and translation quality over commonly emphasized isometric (character length) and lip-sync constraints" Researchers studied 54 professionally dubbed titles. Natural speech and a good translation mattered more than equal text length or exact lip movement. https://arxiv.org/abs/2212.12137
- Netflix, English timed text style guide (guide): "Adult programs: Up to 20 characters per second" An example of a limit for the reading speed of English subtitles. Other languages have other limits. https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-Timed-Text-Style-Guide

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Descript, a video editor, in a customer story published by OpenAI, 2026:** The first version translated for meaning and repaired the timing later. Only 40 to 60 percent of the pieces had a natural speed. The new version gives the model a target number of syllables for each piece. Descript reports 73 to 83 percent, and accepted a slightly lower limit for meaning than in subtitles. In its listening tests, up to 10 percent slower or 20 percent faster still sounded natural. "Probably the number one complaint we heard was that the pace of the speech was unnatural in the translated language" **For you:** Give the translator the available time before it writes. Measure timing and meaning separately, because one can improve while the other gets worse. The author sells something here: OpenAI sells the models, and Descript sells the editor. https://openai.com/index/descript/
- **Four authors at ESTsoft, about their own dubbing system, 2025:** The system estimates how many speech sounds fit in the time, then asks the model to make the translation shorter or longer. In tests with English, Spanish and Korean, the new speech matched the original time better, by up to 24 percent compared with no length limit. "dynamically predicts the optimal phoneme count based on source speech duration and iteratively adjusts the translation length accordingly" **For you:** A target length and a few corrections can work without special rules for each language. The test covers three languages, so measure your own. The author sells something here: The company offers a dubbing service. https://aclanthology.org/2025.emnlp-demos.37

Not found: No report by a team with its full cost for a dubbed minute, including the people who check. The press wrote in December 2025 that Amazon removed computer-made English dubs from some anime series after strong criticism, but we found no report by Amazon itself. Vimeo's own article about its subtitles could not be opened.

## Patterns in it
- [Task Queues](patterns/task-queues.md): Runs the long work in the background, with progress, retries and a way to stop.
- [Checkpointing](patterns/checkpointing.md): Saves the result of every step and every spoken line, so that a restart does not pay for them again.
- [Idempotent Operations](patterns/idempotent-operations.md): Uses a saved line again only if its text, voice, model and settings are the same.
- [Structured Output](patterns/structured-output.md): Gets the translation back with the number of each line, so that lines cannot be lost or moved without a sign.
- [Prompt Chaining](patterns/prompt-chaining.md) (optional): Separates a faithful translation from the later step that makes it shorter or more natural.
- [Human-in-the-Loop (Approval Gate)](patterns/human-in-the-loop.md): Lets a person correct the transcript and the translation before speech is made, and listen to the marked lines after it.
- [Agent Evaluation](patterns/agent-evaluation.md) (optional): Measures text errors, lost meaning and timing on the same set of recordings when you change a model.
- [Graceful Degradation](patterns/graceful-degradation.md): Offers subtitles or a simple voice when separating the background or copying a voice fails.
- [Audit Log](patterns/audit-log.md) (optional): Keeps who allowed a voice to be copied, for what use and when it was withdrawn. Required if you clone voices.
- [Agent Cost Budgeting](patterns/agent-cost-budgeting.md) (optional): Counts the cost for each finished minute and stops a job that would become too expensive.
- [Direct-to-Storage Upload](patterns/direct-to-storage-upload.md) (optional): Sends large files straight to storage, not through the application server.
- [Speaker Diarization](patterns/speaker-diarization.md): Tells which person speaks each line, so that subtitles and new voices belong to the right speaker.
- [Audio Bus Ducking](patterns/audio-bus-ducking.md): Turns the original sound down under a new voice, in the simple version without a separated background.

## Related pages
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Let an AI agent run commands and change files without losing control](let-an-ai-agent-use-tools-safely.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)

## How it fits together
Our summary, not evidence.
1. Check the rights first. You need the right to change the recording, and permission from each person whose voice is copied.
2. Save the original file and never change it. Take the sound out, and note the length and the settings of the job.
3. If there is music or noise, separate the speech from the background. Check at once that both parts exist and are not silent.
4. Transcribe with the time of each word. Detect who speaks if there is more than one person. Mark lines that repeat, overlap or are impossibly fast, because models invent text in silence and music.
5. Join and split the text into full sentences with natural pauses. Do not translate loose pieces of a sentence.
6. Let a person correct names, terms and speakers. Mistakes here are translated and then spoken.
7. Translate numbered lines with the lines around them, a list of terms and the time that each line has. Check that every number came back once and that lines did not move.
8. Make subtitles now. Check the reading speed. Stop here if subtitles are enough.
9. For speech, estimate the length before you create it. If it is too long, shorten the translation first.
10. Create the speech line by line and save each finished line with a key made from everything that changes its sound.
11. Fit the line to its time. Remove silence, use the pause after it, then speed it up a little. Set a limit. Beyond it, change the text or ask a person. Do not cut words without a sign.
12. Put the new speech over the background. Keep the original sound where nobody speaks. Set the loudness for the whole track and avoid clipping.
13. Transcribe the new speech again and compare it with the text that it should say. Send lines that differ to a person. This finds wrong words, not wrong translations.
14. Let somebody who knows the language check the marked lines and a random sample. Listen to the whole video before you publish something important.
15. Publish with a note that the voice was made by a computer, and give the subtitles and the original sound as a choice. Check the rules on such notes in your countries.
16. Calculate the cost for a finished minute. Add transcription, translation, speech, computer time, repeated lines and the time of the people who check. Compare it with subtitles and with a hosted service on the same videos.

## What must stay true
- **Every line has one translation at the right time.** The model joins two lines, and from there each line is spoken one place too early.
- **A restart does not repeat finished work or use old work for changed text.** checkpointing. A crash near the end of a long video costs all the speech again.
- **A saved line is used only if everything that shapes its sound is the same.** The user changes the voice, but some lines still have the old one.
- **Text is checked before it becomes speech.** A wrong name in the transcript is translated, spoken and shown in the subtitles.
- **A copied voice has a recorded permission.** A speaker objects, and nobody can show what was agreed or which videos use the voice.
- **A missing background is reported before speech is created.** After hours of work, the final video cannot be made.

## Tests worth having
- **Longer language:** Dub a fast English talk into German, or another language that needs more syllables. Expect: Long lines are shortened or marked. No line is faster than your limit, and no words disappear without a sign.
- **Joined lines:** Make a fake translator join two lines and repeat an earlier one to keep the count. Expect: The check finds it and translates the group again.
- **Silence and music:** Transcribe a file with a minute of music and a minute of silence. Expect: No invented sentences go to the translation, or they are marked.
- **Two speakers at once:** Use an interview where people interrupt each other. Expect: Uncertain lines are marked, and voices are not mixed in one reference recording.
- **Crash near the end:** Kill the job after 80 percent of the lines, then start it again. Expect: Finished lines are used again, and only the rest is created.
- **Changed text:** Correct one line after the speech is made and run the job again. Expect: Only that line is spoken again, and its subtitle changes too.
- **Background fails:** Stop the separation step when memory runs out. Expect: The person is told before speech is created, and may choose a voice over the quiet original.
- **Wrong word in speech:** Replace one finished line with speech that says something else. Expect: The second transcription marks this line.
- **Wrong meaning:** Put a fluent but wrong translation in the test set. Expect: The person or the meaning check finds it. The second transcription cannot.
- **Permission withdrawn:** Remove the permission of one speaker. Expect: No new speech uses that voice, its recording is deleted, and you can list the videos that contain it.

## Huanshere/VideoLingo
Python tool with a web page that transcribes, translates, subtitles and dubs a video in fixed steps, with files between them. License: Apache-2.0.

**Limits of this example:** Lines that are still too long are cut and listed, so words can be missing until somebody repairs them. Its documentation says that dubbing does not give each speaker a separate voice automatically. Review stops are optional. We found no permission step for copied voices in the files that we read.

**Code and documents:**
- Each block must come back with the same numbered lines, or it is translated again. After three failures the step stops. https://github.com/Huanshere/VideoLingo/blob/7c658ff8ba17/core/translate_lines.py#L28-L44
- The speaking time is estimated first, and a translation that is too long is shortened before speech is made. https://github.com/Huanshere/VideoLingo/blob/7c658ff8ba17/core/_8_1_audio_task.py#L20-L47
- A mild speed-up that keeps the pauses is tried first. Then the pauses are removed and the free time after the lines is used. The speed has an upper limit, and what does not fit is cut later. https://github.com/Huanshere/VideoLingo/blob/7c658ff8ba17/core/_10_gen_audio.py#L156-L171
- The loudness of the whole dub is measured without the silent parts, then changed by one fixed amount. https://github.com/Huanshere/VideoLingo/blob/7c658ff8ba17/core/_12_dub_to_vid.py#L21-L42

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-14 (commit): "Does not claim to fix sentence-level discontinuity" A user heard the voice come near and go far. The authors repaired the loudness and said clearly what stayed unsolved. Lines created one by one can still sound separate. https://github.com/Huanshere/VideoLingo/commit/4404645cd5e3
- 2026-09-27 (commit): "some lines were sped up until they were unintelligible" Speed alone cannot repair a translation that is too long. A limit was added, with a list of the lines that were cut. https://github.com/Huanshere/VideoLingo/commit/eb38ba493a29
- 2026-09-27 (commit): "A block whose expressiveness step failed three times stopped the whole video." The step that makes the text more natural is optional. If it fails, the faithful translation is used and the job goes on. https://github.com/Huanshere/VideoLingo/commit/fb8f94468bd4
- 2026-09-27 (pull request, merged): "pause before the translation (to correct the terminology), pause after the translation" The authors added stops where a person can correct the text while a correction is still cheap. https://github.com/Huanshere/VideoLingo/pull/627

## debpalash/VoiceStudio
Desktop application for creating and copying voices and for dubbing videos, with models that run on the user's computer. License: AGPL-3.0.

**Limits of this example:** The licence of the application does not cover the voice models, and its documentation says that the default model is for non-commercial use. The recorded permission is not required for ordinary speech on the user's own computer. The check of the speech is started by the user and finds wrong words, not wrong translations. Continuing after a crash works only for some engines. The project is young and changes quickly.

**Code and documents:**
- The new speech is transcribed again and compared with the text that it should say. Lines that differ are marked. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/services/dub_qc.py#L137-L155
- After a crash, a saved line is used only if its inputs, sample rate and content still match. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/services/dub_resume.py#L328-L351
- The separated background is used only during speech. Everywhere else the original sound stays. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/services/dub_background.py#L98-L110
- A voice can carry the spoken statement of its owner, the recording and the date. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/migrations/versions/0003_voice_profile_consent.py#L35-L40
- In one of its timing modes, a line that is too long stops the job at once and asks for a change, unless automatic fitting is on. https://github.com/debpalash/VoiceStudio/blob/967c968f7005/backend/api/routers/dub_generate.py#L2852-L2864

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-11 (commit): "(spoken attestation, not a checkbox)" The authors want the owner of the voice to say the permission aloud. It is stronger than a tick, but it is needed only for some features. https://github.com/debpalash/VoiceStudio/commit/7422f20a63b3
- 2026-06-12 (commit): "we keep the generated text authoritative and use the second pass only for MEASUREMENT" The second transcription can be wrong too. It marks lines but does not change the translation. https://github.com/debpalash/VoiceStudio/commit/a12492af07e8
- 2026-11-13 (pull request, merged): "An interrupted dub now reuses finished speech from the same job when every synthesis input still matches." Creating speech is the slow part. The authors save every line, but trust it only with a full key and a check of the file. https://github.com/debpalash/VoiceStudio/pull/4088
- 2026-11-22 (issue): "the failure only surfaces at the very end" A user's report. Separating the background had failed on a small graphics card, and this was seen only after about 10.5 hours of speech creation for a 66-minute video. Check early results first. https://github.com/debpalash/VoiceStudio/issues/4346

## SubtitleEdit/subtitleedit
Subtitle editor written in C#, used for many years. It also transcribes, translates and creates speech from subtitles. License: MIT.

**Limits of this example:** It chose differently. A person works through the subtitle file, and speech is an extra step at the end. It is a desktop program, not a service for many jobs. A line that does not fit is sped up. We saw no upper limit in the code linked below, but the review window shows the speed. The permission is an agreement by the user, not a proof from the speaker.

**Code and documents:**
- The guide tells people to check the text first and to keep the translation short. https://github.com/SubtitleEdit/subtitleedit/blob/be1250fa2fa6/docs/features/translate-speech.md#L30-L37
- A check finds answers with the right number of lines where the model joined two lines and moved the rest. https://github.com/SubtitleEdit/subtitleedit/blob/be1250fa2fa6/src/libuilogic/AutoTranslate/TranslationShiftGuard.cs#L3-L14
- Silence and long pauses are removed first, and up to one second of the gap after the line is used. Only then is speech sped up. https://github.com/SubtitleEdit/subtitleedit/blob/be1250fa2fa6/src/ui/Features/Video/TextToSpeech/TextToSpeechViewModel.cs#L4570-L4602
- The user must accept terms before a voice is copied, and is asked again when the terms change. The legal statements are the authors' own. https://github.com/SubtitleEdit/subtitleedit/blob/be1250fa2fa6/src/ui/Features/Video/TextToSpeech/Engines/VoiceCloningConsent.cs#L7-L25

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-23 (pull request, merged): "the reporter's core ask was that SE should *tell you* when a transcription went badly" Models rarely say that they failed. Simple rules for repeated, overlapping, too fast or too slow lines show where to look. https://github.com/SubtitleEdit/subtitleedit/pull/14019
- 2026-10-21 (issue): "The speedup results in unnatural, overly fast, or distorted speech." A user's request. Exact timing matters for a video, but not always for a sound file. Let the user choose. https://github.com/SubtitleEdit/subtitleedit/issues/16318
- 2026-11-01 (issue): "Auto translate sometimes returned as one and continue translate which make it shift timing by one line" A user's report. The number of lines was right in the end, but the lines were wrong. Counting alone is not a full check. https://github.com/SubtitleEdit/subtitleedit/issues/16555
- 2026-12-05 (pull request, merged): "so users can pick a model by language instead of guessing" No speech model is best for every language. The authors measured several on the same sentences and warn that read speech is easier than films. https://github.com/SubtitleEdit/subtitleedit/pull/17423

## Lessons
- Offer subtitles first. They keep the original voices and are easy to correct (Subtitle Edit).
- Correct the text before speech is made. Later corrections cost more (Subtitle Edit, VideoLingo).
- Check lines by number and by content, because a model can join two and still return the right count (Subtitle Edit).
- Shorten the translation before you speed up the voice, and set a limit for speed (VideoLingo).
- Never hide a line that did not fit. Stop, or list it for a person (VoiceStudio, VideoLingo).
- Test the background separation before the expensive speech step (VoiceStudio).
- Save each line with a key made from all its inputs (VoiceStudio).
- Listen again by machine to find wrong words, and by a person to find wrong meaning (VoiceStudio).
- Keep a record of permission for each copied voice, and check the licence of the voice model itself (VoiceStudio, Subtitle Edit).

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/translate-and-dub-video-or-audio/
