# Convert uploaded videos and deliver them

Accept videos from users, convert them into forms that phones and browsers can play, and deliver them at a quality that fits each connection. Broken files, long jobs, private videos and storage cost must stay under control.

## In short

**Usual way:** We found no survey that counts what teams do. The official guides that we read describe the same main way: upload in parts, convert in the background, make several qualities in small segments, and deliver them through a content delivery network with a permission for private videos. Our judgement is that a team whose product is not video should first compare a hosted service. Such services often charge for minutes stored and minutes watched, so you can estimate the bill before you build.

**Simpler option:** Begin with a hosted video service, or with one MP4 in H.264 and AAC at one sensible size. Let one background worker make it with FFmpeg, together with a thumbnail. Put the file in object storage behind a content delivery network. An MP4 that is prepared for the web can start before it is fully loaded, and the viewer can jump in it. Add several qualities in small segments when videos are long, or when viewers report waiting and blurry pictures. Before you build more, compare the monthly price of a service with your computing, storage, delivery and working time.

**Too much when:** You have a few short clips of your own. Convert them once by hand and serve one MP4 file each. All videos already come in one format that your players support. Check them, make a thumbnail and serve them.

**Traps:**
- **A video is shown as ready only when a viewer can play it from beginning to end.** The page appears, but the playlist names segments that do not exist yet.
- **One broken or hostile file cannot stop other videos.** process-isolation and timeout. One strange file uses all memory, or one stuck process holds the only worker for days.
- **A retry does not repeat work that is already complete, and it ends after a fixed number of attempts.** retry with a limit. A broken file is converted again and again, and new uploads wait behind it.
- **Private means that every file of the video is private.** a permission check on each request to storage or the content delivery network. The page asks for a login, but a copied segment address works for everybody.

**Try first:** Cut the network at 80% of a large upload and connect again. Expect: The upload continues near the same place, and only one video is created.

**Sources:**
- Apple, HLS authoring specification for Apple devices: "Key frames (IDRs) SHOULD be present every two seconds." https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices
- Spotify, about video episodes of podcasts, 2026: In June 2026 new video episodes appeared hours late. Many uploads arrived together, a batch job for old episodes was running, a new conversion setting needed more power, and a bug left about 10% of capacity unused. Some creators uploaded again, because nothing told them that the file had arrived. About four hours passed between the first alerts and the formal response. https://engineering.atspotify.com/2026/07/content-ingestion-and-podcast-video-incident-report
- Chocobozzz/PeerTube: Only enabled qualities that are not larger than the source are made. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/lib/transcoding/transcoding-resolutions.ts#L58-L69
- mediacms-io/mediacms: A long video is cut without converting it. If cutting fails, the whole file is converted in the normal way. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/tasks.py#L234-L266
- jellyfin/jellyfin: One of many checks that decide whether the picture can be copied without converting. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/MediaBrowser.Controller/MediaEncoding/EncodingHelper.cs#L2465-L2471

## Fits when
- Users upload videos in many formats, and others watch them in a browser or an app.
- Videos last longer than a short clip, or viewers have slow and changing connections.
- Some videos are private, or you must know what each one costs.

## Too much when
- You have a few short clips of your own. Convert them once by hand and serve one MP4 file each.
- All videos already come in one format that your players support. Check them, make a thumbnail and serve them.
- Video is a small part of your product. A hosted video service is usually less work than your own system.

## Simpler option
Begin with a hosted video service, or with one MP4 in H.264 and AAC at one sensible size. Let one background worker make it with FFmpeg, together with a thumbnail. Put the file in object storage behind a content delivery network. An MP4 that is prepared for the web can start before it is fully loaded, and the viewer can jump in it. Add several qualities in small segments when videos are long, or when viewers report waiting and blurry pictures. Before you build more, compare the monthly price of a service with your computing, storage, delivery and working time.

## What most teams do
We found no survey that counts what teams do. The official guides that we read describe the same main way: upload in parts, convert in the background, make several qualities in small segments, and deliver them through a content delivery network with a permission for private videos. Our judgement is that a team whose product is not video should first compare a hosted service. Such services often charge for minutes stored and minutes watched, so you can estimate the bill before you build.

**The examples below:** PeerTube and MediaCMS are complete video websites that prepare files before viewing, which is the usual way for public video. Jellyfin converts during playback for a few viewers, which is less usual for a public website. All three run on your own servers, so none of them shows the choice of a paid service. Prices change, so open the price page and compute with your own minutes.
- Apple, HLS authoring specification for Apple devices (standard): "Key frames (IDRs) SHOULD be present every two seconds." Apple gives exact rules for segments, key frames and qualities. PeerTube also uses two seconds, but MediaCMS uses four, so test on real devices. https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices
- Amazon S3, multipart upload overview (official docs): "transmission of any part fails, you can retransmit that part without affecting other parts" Large files are sent in parts, and only a failed part is sent again. The page also explains how to delete unfinished uploads. https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html
- Amazon CloudFront, decide to use signed URLs or signed cookies (official docs): "You want to provide access to multiple restricted files, for example, all of the files for a video in HLS" For a private video with many segments, one signed cookie is easier than a signed link for each file. https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-choosing-signed-urls-cookies.html
- HandBrake documentation, performance (official docs): "Hardware encoders are typically much faster than software encoders, at the expense of some loss in quality and/or larger file sizes." Hardware saves time, but larger files can cost more to store and deliver. The result depends on the encoder and chip, so repeat the test with your videos. https://handbrake.fr/docs/en/latest/technical/performance.html
- Cloudflare Stream, pricing (official docs): "Minutes of video delivered: the total duration of video delivered to end users" An example of a service that charges for minutes stored and delivered, with conversion included. Seen on 24 December 2026, and other services count differently. https://developers.cloudflare.com/stream/pricing/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Spotify, about video episodes of podcasts, 2026:** In June 2026 new video episodes appeared hours late. Many uploads arrived together, a batch job for old episodes was running, a new conversion setting needed more power, and a bug left about 10% of capacity unused. Some creators uploaded again, because nothing told them that the file had arrived. About four hours passed between the first alerts and the formal response. "That change increased the time and processing power each episode requires, and we did not fully account for that added demand in our capacity planning." **For you:** Measure conversion time again after each quality change. Put new uploads before old ones, keep spare capacity, and confirm at once that an upload has arrived. https://engineering.atspotify.com/2026/07/content-ingestion-and-podcast-video-incident-report
- **Mux, a video service, 2026:** When a conversion failed, a half-written segment could be closed as if it were complete. Early reports were treated as single cases, and part of the logs was lost without notice. The team marked all segments from that time as needing a new conversion and cleared copies at the delivery network. "roughly 0.33% of audio and video segments across all VOD assets played back during this timeframe were served in a corrupted state" **For you:** A file that exists may still be incomplete. Check it before it is published, and keep enough records to find and make again everything from a bad period. The author sells something here: Mux sells a video service. https://www.mux.com/blog/22-day-storage-bug
- **Egnyte, a file sharing service for companies, 2018:** The team ran FFmpeg in its own containers and converted after the upload. A health check restarted a worker when no new segments appeared. Graphics chips were faster, but did not pay off for them. Video was served apart from normal traffic. "our analysis showed that it was 90% cheaper to run the video transcoders inhouse" **For you:** Your own system can be much cheaper at a large and steady volume. The number is old and from one company, so compute it with your minutes and include the work of people. https://egnyte.com/blog/post/transcoding-how-we-serve-videos-at-scale
- **CoStar Group, which runs property websites, together with AWS, 2025:** The company replaced a complete video service with cloud storage, a paid conversion service and its own small control program. It makes four picture sizes and never one larger than the source. The article says that costs fell by 80%. "Until February 2025, CoStar used a third-party software as a service (SaaS) provider for their video transcoding and hosting needs." **For you:** There is a middle way. You can buy only the conversion and keep storage, addresses and delivery in your hands. The author sells something here: AWS sells the services described and published the article. https://aws.amazon.com/blogs/media/costar-group-reduces-costs-by-80-using-aws-elemental-mediaconvert
- **Instagram, part of Meta, 2022:** Instagram made nearly the same video twice, once for old players and once for players that change quality. It began to put the existing pictures into the second form without converting them again. The free computing power went to better versions. "Our new encoding scheme reduced the cost of generating our basic ABR encodings by 94 percent." **For you:** Look for work that you do twice. Changing only the container is far cheaper than converting again. https://engineering.fb.com/2022/11/04/video-engineering/instagram-video-processing-encoding-reduction/

## Patterns in it
- [Task Queues](patterns/task-queues.md): Runs conversion outside the web request and shows the state of each job.
- [Input Validation](patterns/input-validation.md): Probes the real content of the file and checks length, size, picture size and streams before long work starts.
- [Process Isolation](patterns/process-isolation.md): Runs the video program apart from the web server, with limits for time, memory, disk and network, because uploaded files can be hostile.
- [Timeout](patterns/timeout.md): Ends a conversion that makes no more progress, together with the process it started.
- [Retry](patterns/retry.md): Repeats temporary failures a few times and stops at once for a broken file.
- [Publish After Commit](patterns/publish-after-commit.md): Shows a quality to viewers only when all its files are complete and checked.
- [Content Delivery Network (CDN)](patterns/cdn.md): Delivers the many small files near the viewer, so that your own server does not send each one again.
- [Direct-to-Storage Upload](patterns/direct-to-storage-upload.md) (optional): Sends large uploads past the web server, straight to storage.
- [Multipart Upload](patterns/multipart-upload.md) (optional): Sends a file in parts, so that a lost connection does not restart the whole upload.
- [Priority Queue](patterns/priority-queue.md) (optional): Makes the first playable quality before the others, and new uploads before old videos.
- [Fan-Out / Fan-In](patterns/fan-out-fan-in.md) (optional): Splits a long video into parts for several workers and joins them when all are ready.
- [Idempotent Operations](patterns/idempotent-operations.md) (optional): Lets the same upload message or job arrive twice without a second video or bill.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Gives a job to another worker when the first one is silent for too long.
- [Orphan Cleanup](patterns/orphan-cleanup.md) (optional): Removes unfinished uploads, temporary parts, and files of deleted videos.
- [Adaptive Bitrate Streaming](patterns/adaptive-bitrate-streaming.md): Lets the player choose between the prepared qualities for each segment, so that a changing connection lowers the quality and does not stop the video.

## Related pages
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Let users upload large files straight to object storage](upload-large-files-directly-to-storage.md)
- [Tell people about events without flooding them](notify-people-without-flooding-them.md)

## How it fits together
Our summary, not evidence.
1. Create a video record with the state "waiting for upload". Give the client a short permission to upload in parts, with a size limit.
2. When the upload ends, accept the message only once. Check the size and put the job in the queue. Tell the user that the file has arrived.
3. Probe the file with a tool such as ffprobe. Do not trust its name or type. Record length, picture size, rotation, frame rate, codecs, sound tracks and brightness range. Refuse what you do not support, with a clear reason.
4. Decide what is needed. If picture and sound already fit, copy them into the new container without converting. This is fast and loses nothing.
5. Choose a few qualities, for example 360p, 720p and 1080p, and never make one larger than the source. Every extra quality costs computing and storage.
6. Make one quality that most devices can play first, then publish. Add the others later with lower priority.
7. Cut each quality at the same moments. Put a key frame at every cut, because a player can only switch at a key frame. Segments of about 4 to 6 seconds are usual. Write a playlist for each quality and one main playlist, for example with HLS.
8. Make thumbnails in a separate small job, not only from the first frame, which is often black. A failed thumbnail must not repeat the conversion.
9. Start with software encoding, one or a few jobs for each machine. Try hardware encoding when the queue is too long. Compare quality at the same file size, and keep the software way for files that the hardware refuses.
10. For very long videos, split at key frames, convert the parts on several workers, and join them when all are there. This also limits what is lost when a worker stops. Do this only when one machine is too slow.
11. Write into a new folder for each attempt. Probe the results and compare their length with the source. Publish the main playlist as the last step.
12. Protect the main playlist and also every segment and thumbnail. Signed cookies suit many small files. With signed links, each link in the playlist needs a permission too. Choose a time limit that is longer than the video.
13. Use new file names for a new version, so that old copies at the content delivery network do no harm. Keep segments there for long and changing playlists only for a short time.
14. Decide how long to keep the original. Without it you cannot convert better later. Cheaper, slower storage is a good place for it.
15. Measure waiting time in the queue, conversion time for each minute of video, failures by reason, playback errors, storage and delivered data. Compute the cost for each uploaded minute and each watched minute.
16. Compare with a service again when one of these grows a lot. A service charges for minutes or data. Your own system also costs spare machines and people who repair it.

## What must stay true
- **A video is shown as ready only when a viewer can play it from beginning to end.** The page appears, but the playlist names segments that do not exist yet.
- **One broken or hostile file cannot stop other videos.** process-isolation and timeout. One strange file uses all memory, or one stuck process holds the only worker for days.
- **A retry does not repeat work that is already complete, and it ends after a fixed number of attempts.** retry with a limit. A broken file is converted again and again, and new uploads wait behind it.
- **Private means that every file of the video is private.** a permission check on each request to storage or the content delivery network. The page asks for a login, but a copied segment address works for everybody.
- **The user knows whether the upload arrived.** task-queues with a visible state. People send the same video again, and this makes a full queue longer.
- **Old and temporary files do not grow without limit.** The disk fills with parts of failed jobs, and then all jobs fail.

## Tests worth having
- **Lost connection:** Cut the network at 80% of a large upload and connect again. Expect: The upload continues near the same place, and only one video is created.
- **Finished twice:** Send the message "upload finished" twice at the same time. Expect: One record and one set of jobs.
- **Not a video:** Upload a text file named .mp4, a cut video file and a file with a false length. Expect: They are refused or fail with a clear reason, without endless retries. The next video works.
- **Strange but valid:** Upload a sideways phone video, one without sound, one with a changing frame rate and one with a very bright HDR picture. Expect: Direction, colours, length and sound are right in the result.
- **Worker stops:** Stop the machine during a long conversion. Expect: Another worker takes the job after a known time. The half-made result is never shown.
- **Process hangs:** Pause the video program so that it runs but writes nothing. Expect: It is stopped, its temporary files are removed, and an alert or a retry follows.
- **Changing connection:** Play the video, make the connection slow, then fast, and jump to a later place. Expect: The quality changes without a stop, and picture and sound stay together.
- **Missing or damaged segment:** Remove one segment and shorten another before the final check. Expect: The check finds both, and this version is not published.
- **Private address:** Copy the address of a playlist, a segment and a thumbnail of a private video, and open them without a login. Expect: All three are refused, also through the content delivery network.
- **Large old batch:** Start converting all old videos and upload a new one at the same time. Expect: The new one is ready in its normal time.

## Chocobozzz/PeerTube
A video website that anybody can run on their own server, written in TypeScript. It accepts uploads, converts them with FFmpeg and plays them in several qualities. License: AGPL-3.0.

**Limits of this example:** The uploaded file is deleted after conversion unless you change a setting. Conversion on the server itself is tried once in the version that we read. Only jobs on separate conversion machines are given out again after a failure. Hardware encoding needs an added profile. Each video is one job for each quality and is not split into parts.

**Code and documents:**
- Only enabled qualities that are not larger than the source are made. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/lib/transcoding/transcoding-resolutions.ts#L58-L69
- Segments of about 4 seconds are stored inside one file for each quality, so there are fewer files to manage. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/packages/ffmpeg/src/ffmpeg-vod.ts#L247-L255
- Needed qualities come before optional ones. Someone who uploaded many videos in the last week waits a little longer. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/lib/transcoding/transcoding-priority.ts#L10-L28
- A failed job on a separate machine goes back to the queue, but only up to a fixed number of failures. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/lib/runners/job-handlers/abstract-job-handler.ts#L313-L328
- Playlists of private videos pass through a permission check when the setting for it is on. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/controllers/static.ts#L58-L68

**What the authors wrote** (the part after the quote is our reading):
- 2026-01-30 (commit): "Do not wait all transcoding tasks to publish the video" Waiting for every quality delayed publishing. One good quality is enough to begin, and small ones got a lower priority. https://github.com/Chocobozzz/PeerTube/commit/0920f5fa822f
- 2025-10-09 (commit): "Allows to have a better audio/video quality (because we don't re-encode these streams) and it saves CPU" Copy what already fits. The code comment also warns that copying only a part can separate picture and sound. https://github.com/Chocobozzz/PeerTube/commit/f04a11f74def
- 2021-06-07 (issue): "the last PUT request of a resumable upload can be triggered multiple times" The end of an upload can arrive twice. Accepting it must be safe to repeat. https://github.com/Chocobozzz/PeerTube/issues/4173
- 2026-06-17 (commit): "Abort ffmpeg and HTTP requests on timeout" Marking a job as late is not enough. The program that it started must end too. https://github.com/Chocobozzz/PeerTube/commit/481546defd75

## mediacms-io/mediacms
A video and media website for schools, companies and other groups, written in Python with Django and Celery. It splits long videos into parts for several workers. License: AGPL-3.0.

**Limits of this example:** Splitting and joining add many states, and open reports describe parts that stay on disk and work that is repeated for a small failure. By default it makes the two smallest qualities, even when the source is smaller. The preview jobs share the worker code of the full conversion.

**Code and documents:**
- A long video is cut without converting it. If cutting fails, the whole file is converted in the normal way. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/tasks.py#L234-L266
- Parts are joined only when every expected part has a file. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/models/encoding.py#L167-L183
- Known errors of a broken file are not repeated, and others get one retry. The result is probed before it counts as success. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/tasks.py#L505-L523
- A warning that quality can change between parts, and the chosen distance of 4 seconds between key frames. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/helpers.py#L25-L38
- The web server can ask this small check whether a user may have a file, and an unknown file is refused. https://github.com/mediacms-io/mediacms/blob/2195cad79b84/files/views/media_auth.py#L194-L210

**What the authors wrote** (the part after the quote is our reading):
- 2023-12-18 (issue): "Original and encoded media files are directly accessable from the web" A private page did not protect the files behind it. The report was closed in May 2026, after the web server got a permission check. https://github.com/mediacms-io/mediacms/issues/941
- 2026-04-14 (issue, comment): "it's not getting queried constantly in the case of HLS for example" One view asks for many segments. The answer about permission is kept for a short time, so a removed right does not end access at once. https://github.com/mediacms-io/mediacms/issues/941#issuecomment-4241580108
- 2026-11-10 (issue): "if a large video failed just the preview image encoding, this is really wasteful" Keep small side jobs apart, and repeat only the step that failed. The report was open when we checked. https://github.com/mediacms-io/mediacms/issues/1638
- 2023-12-21 (issue): "If one chunk fails in an encoding, the chunks are not cleaned up." Splitting needs a cleaning job for failed work, not only for success. This report was also still open. https://github.com/mediacms-io/mediacms/issues/942

## jellyfin/jellyfin
A media server for private collections of films and series, written in C#. It plays files as they are when it can, and converts during playback when it must. License: GPL-2.0.

**Limits of this example:** This project chose differently. It does not prepare all qualities before viewing. That saves storage, but every viewer who needs conversion uses the processor or graphics chip at that moment. This suits few viewers with many files, not a video that thousands watch at once. It has no public upload flow like the other two.

**Code and documents:**
- One of many checks that decide whether the picture can be copied without converting. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/MediaBrowser.Controller/MediaEncoding/EncodingHelper.cs#L2465-L2471
- An existing segment is sent at once. If the viewer jumps far ahead, conversion starts again at the new place. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/Jellyfin.Api/Controllers/DynamicHlsController.cs#L1466-L1499
- When the setting is on, conversion pauses if it is far enough ahead of the viewer. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/MediaBrowser.Controller/MediaEncoding/TranscodingThrottler.cs#L116-L125
- If the player is silent for too long, the conversion is stopped. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/MediaBrowser.MediaEncoding/Transcoding/TranscodeManager.cs#L173-L190
- At start and once a day, temporary files older than one day are removed. https://github.com/jellyfin/jellyfin/blob/ca053075f5bf/Emby.Server.Implementations/ScheduledTasks/Tasks/DeleteTranscodeFileTask.cs#L66-L90

**What the authors wrote** (the part after the quote is our reading):
- 2024-03-15 (pull request, merged): "we need to delete segments based on client download progress" The converter and the viewer move at different speeds. Deleting by the converter's progress removed segments that were still needed. https://github.com/jellyfin/jellyfin/pull/11161
- 2026-08-04 (pull request, merged): "Killing that job cancelled the same token request A was using." Two requests for one video can disturb each other. Conversion on demand needs careful locks. https://github.com/jellyfin/jellyfin/pull/17536
- 2026-09-24 (pull request, merged): "This assumption seems to be wrong for remux playlists." When the picture is only copied, segments follow the key frames of the source and are not equally long. Use the real times. https://github.com/jellyfin/jellyfin/pull/18186
- 2026-03-04 (pull request, merged): "Some native HLS clients may stall during playback if the actual segment durations differ significantly from what the manifest announces." A playlist can be readable and still be wrong. Compare its times with the real segments, and test on real devices. https://github.com/jellyfin/jellyfin/pull/16341

## Lessons
- Publish after the first good quality, and make the others later (PeerTube).
- Do not convert what the player can already play (PeerTube, Jellyfin).
- Prepare popular videos before viewing. Convert on demand when most files are watched rarely and viewers are few (Jellyfin shows the second way).
- Split long videos only when one machine is too slow, because joining, retries and cleaning become harder (MediaCMS).
- Put a key frame at each cut, and check the real length of segments (MediaCMS, Jellyfin).
- Check permission for every file, not only for the page (MediaCMS, PeerTube).
- Separate broken files from temporary failures, limit retries, and stop the video program too (MediaCMS, PeerTube).
- Clean temporary files by age and by what the viewer has received (Jellyfin, PeerTube).

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/convert-and-deliver-video/
