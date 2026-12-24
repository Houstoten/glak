# Voice Stealing

Play at most a fixed number of sounds at once. When a new one needs a place, end the one that people will miss least, with a quick fade.

Also called: Note Stealing, Polyphony Limit, Voice Allocation

## In a real project: sfztools/sfizz
sfizz, an open-source sampler library in C++ that plays instruments in the SFZ format.

- What it does: Notes that are already fading give way first, then held notes by a rule that the instrument can choose. The taken note fades out quickly while spare voices play the new one.
- Limits: Which note is missed least is a matter of taste. The default rule for held notes is simple, and the order "released first" is new, so listen to your own instruments.
- The order of victims is written in one function. If only held notes are left, a sound that is started by lifting a key does not start. https://github.com/sfztools/sfizz/blob/fd0fdf71b712/src/sfizz/VoiceManager.cpp#L347-L384
- All voices that belong to the same note end together. https://github.com/sfztools/sfizz/blob/fd0fdf71b712/src/sfizz/VoiceManager.cpp#L258-L265
- There are more voices than the limit, so that taken voices can finish their fade. https://github.com/sfztools/sfizz/blob/fd0fdf71b712/src/sfizz/VoiceManager.cpp#L216-L220
- 2026-12-17 (pull request, merged): "The engine stealer takes the oldest voice, and held notes are usually the oldest" Lifting some keys made the notes that were still held disappear. Age alone was a poor rule. https://github.com/sfztools/sfizz/pull/1398
- 2020-06-14 (pull request, merged): "voices that were started at the same time" The authors linked the voices of one note, so that stealing can treat them as one. https://github.com/sfztools/sfizz/pull/272

## In a real project: FluidSynth/fluidsynth
FluidSynth, a synthesizer that plays MIDI music with SoundFont instruments. Many programs use it.

- What it does: Every voice gets a score from its age, loudness and state, and the lowest score ends. Users can change the weights and mark important channels.
- Limits: Voices are judged one by one, so one half of a stereo note can go. In the code that we read, a taken voice is set to finished at once, without a fade.
- New voices get a high score, so that a chord does not take its own notes. https://github.com/FluidSynth/fluidsynth/blob/e007fbf1b7d6/src/synth/fluid_voice.c#L2046-L2059
- One pass over all voices finds a free one or the one with the lowest score. https://github.com/FluidSynth/fluidsynth/blob/e007fbf1b7d6/src/synth/fluid_synth.c#L5355-L5387
- 2010-05-26 (issue): "seems to steal the first newly allocated voice to give it to the second" A note with two samples took its own first voice. Users heard only one side of new piano notes. https://github.com/FluidSynth/fluidsynth/issues/27
- 2017-12-02 (pull request, merged): "I want those drone notes protected from killing, as it is very noticeable if one of them goes away." A long, steady note is old, so the general rule liked to take it. The user must be able to say what is important. https://github.com/FluidSynth/fluidsynth/pull/294

## Problem
Each playing note or sound effect costs computing time. A voice is one such running sound. With the sustain pedal down, or in a big explosion, their number grows until the audio thread is too late and everything crackles. If new sounds are simply refused, the key that the player has just pressed is silent, which is the most noticeable mistake.

## How it works
Make all voices before playing starts, and set a limit that the slowest device can play. For a new sound, take a free voice. If there is none, choose a victim by a clear order: first notes whose key is already up and that fade out anyway, then quiet or old ones. Protect what people notice, such as the newest notes, the bass or speech. Fade the victim out in a few milliseconds. Keep some spare voices, so that the new sound can start at once while the old one fades. One key can use several voices, for example left and right. Treat them as one group, or half a note remains.

## Fits when
- You write a synthesizer, a sampler or a game mixer in which many sounds can overlap
- Long fades or a sustain pedal make voices pile up

## Leave it out when
- The engine or framework does it already. Set its limit and priorities, as in the synthesiser class of JUCE or the voice limit of a game engine
- Only a few sounds can ever play at once, and the slowest device can play all of them
- The sound is calculated before anybody hears it. There is time for every voice, so use no limit
- Every sound matters, such as alarms or speech. Give them their own voices that are never taken

## Costs
- Some notes end early. With a low limit, people hear it
- The rule is a matter of taste, so it needs listening and often a setting for each instrument

## Instead of it
- [Load Shedding](load-shedding.md): Refuse the new sound instead if the ones that play now matter more, as with speech or alarms.
- [Audio Bus Ducking](audio-bus-ducking.md): If the device can play all sounds and they only cover each other, make some of them quieter instead of ending them.
