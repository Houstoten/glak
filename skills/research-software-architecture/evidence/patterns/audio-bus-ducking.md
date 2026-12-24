# Audio Bus Ducking

Lower a whole group of sounds, such as the music, while something more important plays, and raise it smoothly afterwards, so that speech can be understood.

Also called: Ducking, Sidechain Ducking, Voice-Over Ducking

## Seen in these pages
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Turns the original sound down under a new voice, in the simple version without a separated background.

## In a real project: esphome/esphome
ESPHome, software for small home devices, among them voice assistants with a loudspeaker.

- What it does: Ducking by events. Each source in the mixer has its own reduction, and an action sets the depth in decibels and the time of the change.
- Limits: The user's configuration must send both actions, down and up. If the second one is missing, the music stays quiet. The mixer does not listen for speech itself.
- The action sets a target and a length. It does not change the sound at once. https://github.com/esphome/esphome/blob/5bece52e8f58/esphome/components/mixer/speaker/mixer_speaker.cpp#L330-L333
- The reduction is applied once to each piece of sound, before mixing. The comment warns about lowering the same piece twice. https://github.com/esphome/esphome/blob/5bece52e8f58/esphome/components/mixer/speaker/mixer_speaker.cpp#L313-L325
- 2026-09-14 (pull request, merged): "adds thread-safety and the ability to ramp volume changes" Ducking became one use of a general gain that moves in small steps. The authors made it for changes of the normal volume too. https://github.com/esphome/esphome/pull/19300

## In a real project: obsproject/obs-studio
OBS Studio, a program for recording and live streaming.

- What it does: Ducking by sidechain. A compressor on the music or game sound measures the microphone, so nobody has to report when the presenter speaks.
- Limits: It reacts to all sound of the microphone, not only to words. There are attack and release times but no hold time in the code that we read.
- The loudness is followed in the other source, fast when it rises and slower when it falls, by two settings. https://github.com/obsproject/obs-studio/blob/1aa92f2402ef/plugins/obs-filters/compressor-filter.c#L340-L354
- The gain is worked out from that loudness and applied to the filter's own sound, for every sample. https://github.com/obsproject/obs-studio/blob/1aa92f2402ef/plugins/obs-filters/compressor-filter.c#L356-L369
- 2026-02-27 (issue): "ducks music even when mic is muted" A user's report, still open when we looked. Decide whether the trigger is measured before or after the mute button, and test it. https://github.com/obsproject/obs-studio/issues/13170
- 2018-01-23 (commit): "Fix hard cross-lock when using ducking" One source now needs data from another. We read this as two threads that waited for each other. Keep the exchange between them small. https://github.com/obsproject/obs-studio/commit/4eb5be490300

## Problem
Music, effects and speech play together, and the speech cannot be understood. Making speech louder soon reaches the highest possible level and distorts. Making music quiet all the time makes the rest dull. If each screen lowers the music itself, two lines of speech lower it twice, one of them raises it too early, or a crash leaves it quiet for ever.

## How it works
Send every sound through a group, called a bus, such as music, effects or speech. Put one ducker on the music bus. It keeps a gain, a factor between silence and full volume, that is multiplied with the user's own volume and never replaces it. There are two ways to control it. With events, the app reports the start and end of each line of speech. This is exact and simple when you play the speech yourself. With a sidechain, a compressor (an effect that lowers loud sound) listens to the speech bus and lowers the music bus. This is needed when nobody announces the speech, as with a live microphone.

## Fits when
- Speech, warnings or instructions play over music or effects
- A streamer or presenter speaks live over other sound

## Leave it out when
- The other sound belongs to another app. On phones, tell the system what you play and let it lower or pause the others
- The platform already lowers your music. A second ducker would lower it twice
- Your engine or mixer has a ducking effect or a compressor with a sidechain. Use it, and set only its values
- The background is speech too, such as a podcast. Pause it, because people miss words that are only quieter

## Costs
- Bad settings give "pumping", a volume that is heard going up and down
- Every sound must go through the right bus. One that goes directly to the main output is not lowered

## Instead of it
- [Voice Stealing](voice-stealing.md): If the problem is too many sounds at once, end the least important ones. Ducking keeps all sounds playing and only makes them quieter.

## Often used together in the pages
[Agent Cost Budgeting](agent-cost-budgeting.md), [Agent Evaluation](agent-evaluation.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Prompt Chaining](prompt-chaining.md), [Speaker Diarization](speaker-diarization.md), [Structured Output](structured-output.md)
