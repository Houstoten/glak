# Webhook Signature Verification

Prove that a webhook came from the expected sender, unchanged and recent, by checking a signature over its exact bytes before using anything in it.

Also called: Signed Webhooks, HMAC Webhook Authentication

## Problem
A webhook endpoint is a public URL. Anyone who finds it can post a believable body, such as "payment succeeded". An address in the network or a hard-to-guess URL is weak proof, and a real request that was recorded can be sent again later.

## How it works
Sender and receiver share a secret, or the sender publishes a public key. The sender signs the event id, the time of the attempt and the exact body. The receiver reads the raw bytes, computes the expected signature, compares it in constant time, and checks that the signed time is recent. Only then does it parse the body. Any problem, including a missing header, means rejection with a 400 or 401 reply and nothing stored. Accept a list of secrets so that they can be changed without lost events. A valid signature proves who sent the request.

## Fits when
- Any endpoint that acts on calls from an outside system
- You send webhooks, and your customers must be able to trust them

## Leave it out when
- Both services are yours and already prove their identity to each other, for example with mutual TLS
- The sender offers no signature. Then use the call only as a reason to fetch the current state from the sender's API

## Costs
- Each provider has its own header, encoding and signed text
- A proxy that changes the body breaks every request
