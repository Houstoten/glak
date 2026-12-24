# WebRTC

Enable direct peer-to-peer audio, video, and arbitrary data exchange between browsers using standardized APIs with built-in NAT traversal and encryption.

Also called: Web Real-Time Communication, RTCPeerConnection, Peer-to-Peer Media, WebRTC API

## Seen in these pages
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Carries sound between a browser or app and the server over changing networks. The usual choice for browsers and apps.

## In a real project: jitsi/lib-jitsi-meet
The browser library behind the Jitsi Meet video meetings, written in TypeScript.

- What it does: With two people, media goes directly between their browsers. When a third person joins, or a feature needs the server, the call moves to a media server that forwards the streams.
- Limits: Two connections and the switch between them add much code. For a small product, sending all media through a server is simpler, and direct calls usually show each person the network address of the other.
- The rule for a direct call: one other person, no transcription, no translation, and no earlier fallback. https://github.com/jitsi/lib-jitsi-meet/blob/5bb26c942cff/JitsiConference.ts#L1483-L1500
- A direct call that runs through a slow relay is given up if the media server has a better path. https://github.com/jitsi/lib-jitsi-meet/blob/5bb26c942cff/JitsiConference.ts#L1901-L1940
- 2026-09-17 (commit): "fall back to the JVB when p2p is not fit to carry the call" JVB is the media server. A direct connection is not always the better one, so the client compares both. https://github.com/jitsi/lib-jitsi-meet/commit/0be89f7e966d
- 2026-09-21 (commit): "require the p2p tcp relay cost to hold before falling back" A few days later the client had to wait for a second bad sample, and a sender that stayed stopped after the switch was fixed. The switch itself is the difficult part. https://github.com/jitsi/lib-jitsi-meet/commit/efdfd83c8ad7

## Problem
Real-time communication applications such as video conferencing, voice calls, multiplayer games, and collaborative editing require sub-second latency bidirectional media and data streams that HTTP cannot provide.

## How it works
WebRTC solves these problems through a layered protocol architecture exposed via browser-native JavaScript APIs. Three core interfaces form the foundation. RTCPeerConnection establishes and manages encrypted peer-to-peer connections for media and data transport. MediaStream and MediaStreamTrack capture audio and video from local cameras, microphones, and screens. RTCDataChannel provides a bidirectional channel for arbitrary binary or text data over the same peer connection.

## Fits when
- Real-time audio and video communication between two or more participants such as video conferencing, telehealth, or virtual classrooms
- Low-latency bidirectional data exchange for multiplayer gaming, collaborative editing, or real-time IoT device control
- Privacy-sensitive applications where end-to-end encryption is mandatory and server-side access to media content must be avoided
- Browser-to-browser or browser-to-native-app communication without requiring users to install additional software

## Leave it out when
- One-to-many broadcast with hundreds or thousands of passive viewers where HLS or DASH streaming via CDN is more appropriate
- Applications requiring server-side media processing such as transcription, recording, or content moderation without additional media server infrastructure
- Simple unidirectional server-to-client data push where Server-Sent Events or WebSocket provide lower complexity
- Environments where UDP is blocked network-wide making ICE connectivity impossible even with TURN relay

## Costs
- A signaling server is still required for connection establishment because WebRTC deliberately does not define a signaling protocol
- NAT traversal infrastructure including STUN and TURN servers must be provisioned and maintained with approximately 20 percent of connections requiring TURN relay
- Peer-to-peer mesh topology does not scale beyond four to five participants without SFU or MCU server infrastructure
- Each peer bears the CPU and bandwidth burden of encoding and decoding media streams which strains mobile devices in multi-party calls

## Instead of it
- [WebSocket](websocket.md): Take that for text and data through your server. It is much simpler if you do not need live audio or video.
- [Adaptive Bitrate Streaming](adaptive-bitrate-streaming.md): Store a video or sound in several qualities, cut into short matching segments, so that the player can choose a quality for each segment that fits the connection at that moment.
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.
- [Server-Sent Events](server-sent-events.md): Push real-time updates from server to client over a persistent unidirectional HTTP connection using the browser-native EventSource API and text/event-stream protocol.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Conversation History Management](conversation-history-management.md), [Human-in-the-Loop (Approval Gate)](human-in-the-loop.md), [Tool Use (Function Calling)](tool-use.md), [Turn Detection](turn-detection.md), [Streaming Pipeline](streaming-pipeline.md)
