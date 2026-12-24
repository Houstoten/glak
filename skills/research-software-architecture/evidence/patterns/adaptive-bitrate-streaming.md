# Adaptive Bitrate Streaming

Store a video or sound in several qualities, cut into short matching segments, so that the player can choose a quality for each segment that fits the connection at that moment.

Also called: ABR, Adaptive Streaming, HLS and DASH Streaming, Automatic Video Quality

## Seen in these pages
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Lets the player choose between the prepared qualities for each segment, so that a changing connection lowers the quality and does not stop the video.

## In a real project: video-dev/hls.js
hls.js, a JavaScript library that plays HLS video in browsers. The rule that chooses the quality runs in the visitor's browser.

- What it does: Measure the speed of arriving segments with two averages and use the lower one. Also watch the segment that is loading now, and stop it early if it would arrive after the buffer is empty.
- Limits: This is only the player side. Somebody must still make the matching qualities. Limiting the quality to the size of the player is off by default. An open report from December 2026 says that a fast switch down can still choose another codec.
- Two averages with different memory. The lower one counts, so the player is careful when the speed rises again. https://github.com/video-dev/hls.js/blob/7d51214f06e4/src/utils/ewma-bandwidth-estimator.ts#L74-L84
- The check during loading. It compares the time that is still needed with the seconds that are left in the buffer. https://github.com/video-dev/hls.js/blob/7d51214f06e4/src/controller/abr-controller.ts#L328-L337
- The normal choice leaves out qualities that this playback cannot join safely. https://github.com/video-dev/hls.js/blob/7d51214f06e4/src/controller/abr-controller.ts#L929-L946
- 2021-08-25 (issue): "it took whole 57 seconds to figure out and change to lower quality" A user's test with a sudden drop of speed. Checking only between segments is too late, and even a check during loading needed repairs. https://github.com/video-dev/hls.js/issues/4291
- 2021-01-03 (pull request, merged): "Prevent ABR level switching to different codec sets that would break playback." Bitrate is not the only condition. A quality with another codec can stop the video. https://github.com/video-dev/hls.js/pull/3357
- 2026-11-09 (pull request, closed without a merge on GitHub): "is a prediction from the browser's decode performance history, not a capability check like" This change was not accepted. The browser predicted that one quality would not play smoothly, so the player never used it. The author wanted to allow it, but then advised against it, because the prediction may be right. The question is still open. https://github.com/video-dev/hls.js/pull/8150

## Problem
One video file has one bitrate, which is the amount of data for each second. If it is high, people with a slow connection wait again and again. If it is low, everybody gets a blurry picture. The speed also changes during playback, for example when a phone leaves the Wi-Fi. A choice made once at the start is soon wrong.

## How it works
Encode the same content in a few qualities, called variants. Cut all of them at the same times into segments of a few seconds, and list them in a playlist. HLS and MPEG-DASH are the two common formats. The files lie on a normal web server. The player does the choosing. It measures how fast segments arrive and how many seconds are already loaded, which is the buffer. Then it asks for the next segment in the highest quality that should arrive in time. It goes up carefully and goes down before the buffer is empty. This is not live conversion on the server for each viewer.

## Fits when
- Videos are longer than a short clip, and viewers have slow or changing connections
- Many people watch the same recorded or live content, and a delay of some seconds is acceptable

## Leave it out when
- You have a few short clips. One MP4 that is prepared for the web is simpler and starts quickly
- A hosted video service or your media platform already makes the variants and brings a player. Use them
- People talk to each other. Use WebRTC, which has its own way to adapt
- All viewers are on one fast, known network, such as a screen in your own building

## Costs
- Each variant needs encoding time and storage, and one long video becomes thousands of files
- The quality can change visibly, and a bad rule makes it jump up and down
- Private videos need a permission check for every playlist and segment
- Errors in the segments or playlists appear only on some devices or only at a switch

## Instead of it
- [WebRTC](webrtc.md): For a conversation every second of delay hurts. WebRTC adapts too, but it sends live streams and not stored segments.

## Often used together in the pages
[Fan-Out / Fan-In](fan-out-fan-in.md), [Process Isolation](process-isolation.md), [Content Delivery Network (CDN)](cdn.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Timeout](timeout.md)
