# Middleware

Structure request processing as an ordered pipeline of composable functions that can inspect, transform, or short-circuit requests before reaching the core handler.

Also called: Middleware Pipeline, Request Pipeline, HTTP Middleware, Middleware Stack

## Problem
Web applications and distributed systems require multiple layers of processing before a request reaches its final handler. Authentication must be verified, input must be validated, headers must be set, responses must be compressed, errors must be caught, and cross-origin policies must be enforced.

## How it works
Organize request processing as a pipeline of discrete middleware functions. Each middleware receives a context (the request-response pair) and a reference to the next middleware in the chain. A middleware can execute preprocessing logic before calling next, execute postprocessing logic after next returns, or short-circuit the pipeline entirely by returning a response without invoking next. Two execution models exist. The linear model (Express.js) advances forward through the chain with no automatic return to previous middleware.

## Fits when
- HTTP request-response processing in web servers and frameworks requiring cross-cutting concerns
- Applications needing configurable processing pipelines that vary by deployment environment
- Systems where third-party extensibility through a plugin interface is desired
- Message processing pipelines where messages pass through validation, enrichment, transformation, and routing stages

## Leave it out when
- Simple applications with one or two routes and no cross-cutting concerns where inline handler logic suffices
- Business logic specific to a single route that belongs in a route handler or service layer
- Systems requiring strong typing across pipeline stages where the uniform middleware signature is too constraining
- CPU-bound processing where the overhead of function call chains adds measurable latency

## Costs
- Middleware ordering is critical and errors are silent, producing hard-to-diagnose bugs when CORS runs after error handling or authentication runs after authorization
- Long middleware chains add per-request latency, especially when middleware performs I/O such as database lookups or external auth calls
- Requests flow through many functions, making it difficult to trace which middleware modified a header, set a status code, or swallowed an error
- Middleware communicates by mutating the shared context object, creating invisible data dependencies between seemingly independent components
