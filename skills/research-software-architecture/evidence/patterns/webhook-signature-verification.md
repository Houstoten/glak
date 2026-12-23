# Webhook Signature Verification

Prove that a webhook came from the expected sender, unchanged and recent, by checking a signature over its exact bytes before using anything in it.

Also called: Signed Webhooks, HMAC Webhook Authentication

## Seen in these pages
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Checks that a message about a payment really comes from the provider. Required if you accept such messages.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Checks the signature over the exact raw body, compares it in constant time, and rejects old timestamps where the provider signs one.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Signs the event id, timestamp and exact body with a secret for each endpoint. Supports two secrets during a change.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Proves who sent a webhook. This runs on the raw bytes before parsing and does not replace checking the content.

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

## Needs
- [Secrets Management](secrets-management.md): The shared secret must be stored safely and be replaceable.

## Often used together in the pages
[Dead Letter Queue](dead-letter-queue.md), [Retry](retry.md), [Idempotent Operations](idempotent-operations.md), [Webhooks](webhooks.md), [Pessimistic Locking](pessimistic-locking.md), [Reconciliation](reconciliation.md)
