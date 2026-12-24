# Run models on your own or rented GPUs

Serve a model to users, or process a large batch with it, on graphics processors that you control, without running out of memory, losing work or paying for idle machines.

## In short

**Usual way:** The official guides below give similar advice. Use a known serving program that batches requests, keep model files close to the machine, scale on waiting or running requests and not on GPU use alone, and use spot machines for batch work that saves its progress. A small service can start with one server. Teams that already use Kubernetes often add a platform for scaling and gradual releases.

**Simpler option:** Start one well-known serving program with one model on one GPU, behind your own backend. Give it a fixed model version, a limit on waiting requests, a health check and a time limit. For a nightly batch, start one machine, save each finished part, and stop the machine at the end. Add a cluster, automatic scaling or several models only when measurements show the need.

**Too much when:** Traffic is low or comes in short bursts, and a paid API meets your rules for data. An idle GPU costs as much as a busy one. The model is small and fast enough on a normal processor. Measure this first.

**Traps:**
- **A request that cannot be served in time is refused, not kept forever.** Without a bounded-queue and load-shedding, waiting work grows faster than the GPU can finish it. Users give up, and the GPU still calculates answers that nobody reads.
- **The machine gets requests only when the model is ready.** Without a real health-check, the first requests reach a server that is still loading. They fail or time out during every scale-up.
- **Each caller receives the answer to its own request, from the model it asked for, and with an honest status.** When batching mixes up answers or hides an error, the caller stores a wrong answer as a good one. Monitoring shows only successes.
- **No finished part exists only on a machine that can disappear.** Without checkpointing outside the machine, one interruption repeats hours of paid work.

**Try first:** Send more parallel requests than planned, all with the longest input and output that you allow. Expect: The server does not crash. Some requests are refused quickly with a clear status, and the metrics show why.

**Sources:**
- Google Cloud, Best practices for autoscaling LLM inference workloads with GPUs on GKE: "We recommend queue size autoscaling when optimizing throughput and cost" https://docs.cloud.google.com/kubernetes-engine/docs/best-practices/machine-learning/inference/autoscaling
- Chitral Patil at GEICO, an insurance company, 2026: The author measured the same models on the same GPU with different traffic. The cost per token changed by up to 36 times, depending on how busy the GPU was. With few requests, the machine was mostly idle and still cost the full price per hour. https://www.geico.com/techblog/when-cheaper-llm-hosting-gets-expensive/
- vllm-project/vllm: On NVIDIA and AMD GPUs the memory for running requests is set from what is really free after the warm-up. Older advice to choose a lower value by hand no longer fits here, unless another program uses the same GPU. https://github.com/vllm-project/vllm/blob/cd32c411e036/docs/configuration/optimization.md#L29-L36
- kserve/kserve: One copy of the service stays on by default. Stopping at zero is a choice. https://github.com/kserve/kserve/blob/cff110d05552/pkg/apis/serving/v1beta1/component.go#L83-L85
- skypilot-org/skypilot: Automatic restart helps only if progress is saved outside the machine. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/docs/source/examples/managed-jobs.rst#L214

## Fits when
- You have already chosen an open or own model, and it passed your test.
- Volume is steady enough to keep a GPU busy, or the data must stay on machines you control.
- A large batch must be processed, and it can be split and repeated.

## Too much when
- Traffic is low or comes in short bursts, and a paid API meets your rules for data. An idle GPU costs as much as a busy one.
- The model is small and fast enough on a normal processor. Measure this first.
- A provider already runs the same open model and charges per call. You can move to your own machines later.

## Simpler option
Start one well-known serving program with one model on one GPU, behind your own backend. Give it a fixed model version, a limit on waiting requests, a health check and a time limit. For a nightly batch, start one machine, save each finished part, and stop the machine at the end. Add a cluster, automatic scaling or several models only when measurements show the need.

## What most teams do
The official guides below give similar advice. Use a known serving program that batches requests, keep model files close to the machine, scale on waiting or running requests and not on GPU use alone, and use spot machines for batch work that saves its progress. A small service can start with one server. Teams that already use Kubernetes often add a platform for scaling and gradual releases.

**The examples below:** vLLM, KServe and SkyPilot cover the usual parts, which are the serving program, the platform and the batch jobs. Immich is different. It uses one small container that loads models when needed and ends itself when nobody uses it.
- Google Cloud, Best practices for autoscaling LLM inference workloads with GPUs on GKE (official docs): "We recommend queue size autoscaling when optimizing throughput and cost" Scale on waiting requests when total output and cost matter most, and on running requests when answers must come faster than that allows. The same page warns that GPU use does not show how much work is really done. https://docs.cloud.google.com/kubernetes-engine/docs/best-practices/machine-learning/inference/autoscaling
- Google Cloud, Best practices for batch inference on GKE (official docs): "Ensure your batch inference code implements checkpointing to handle potential preemption events." Batch work fits spot machines, but only if it can continue from the last finished batch. https://docs.cloud.google.com/kubernetes-engine/docs/best-practices/machine-learning/inference/batch-inference
- Google Cloud Run, Best practices for AI inference with GPUs (official docs): "Your service could fail to start if the download target is down, and the underlying model downloaded could change" This is the risk of fetching model files from the internet at every start. The page compares safer places for the files. https://cloud.google.com/run/docs/configuring/services/gpu-best-practices
- Amazon EC2, Best practices for Spot Instances (official docs): "Spot Instances are recommended for stateless, fault-tolerant, flexible applications." Use these cheaper machines only for work that survives a sudden stop. Amazon's warning normally comes two minutes before, and it is not guaranteed. https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/spot-best-practices.html
- vLLM, Security (official docs): "vLLM does not provide isolation between tenants that share the same server process." Limits and separation for each customer belong in front of the model server. https://docs.vllm.ai/en/latest/usage/security.html

No good source found: We found no independent survey of how companies share GPUs between customers, or of how often they buy or rent them. The sources here are official documents, and the cloud providers among them sell GPU machines.

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Chitral Patil at GEICO, an insurance company, 2026:** The author measured the same models on the same GPU with different traffic. The cost per token changed by up to 36 times, depending on how busy the GPU was. With few requests, the machine was mostly idle and still cost the full price per hour. "A GPU running at 25 percent utilization makes the real cost per token roughly four times higher than a full-utilization estimate." **For you:** Calculate the cost with your real traffic, including quiet hours. A price for a fully busy GPU is the best case, not a forecast. https://www.geico.com/techblog/when-cheaper-llm-hosting-gets-expensive/
- **Anthropic, the company behind the Claude models, 2025:** Three faults in routing, settings and a compiler made some answers worse for several weeks in August and September 2025. The reports from users were confusing, because each fault hit different machines in a different way. Tests and small first releases had not shown the problem. The team then planned more sensitive tests and constant checks on the live systems. "The evaluations we ran simply didn't capture the degradation users were reporting" **For you:** Watch the quality of answers on the live system, separately for each machine type and version. Speed and error rates can look normal while answers get worse. The author sells something here: Access to its models. https://www.anthropic.com/research/a-postmortem-of-three-recent-issues
- **Snowflake, a data platform, 2025:** Snowflake turned large amounts of text into search vectors, but its GPUs were mostly waiting. Only a tenth of the time went into the model. The rest was preparing text and packing results on the normal processor. After the team ran these steps at the same time and put several copies of the model on one GPU, its live service handled three times as much. The title names 16 times. We could not open the page a second time to check which test that number comes from. "accounts for just 10% of total compute time" **For you:** Before you rent more GPUs, measure what the current one waits for. With small models it is often the normal processor. The author sells something here: A data platform that includes this service. https://www.snowflake.com/en/blog/engineering/embedding-inference-arctic-16x-faster/
- **JonLuca, about the models at Weights, a service where users train and run their own models, 2025:** New machines started slowly, because the model files came over the network. The team put a shared fast store near the machines, filled it before each release, and read the files through memory. Load times fell by over 80%. "Our largest models took up to 12 minutes to load from NAS storage and around 2 minutes from ephemeral filesystems" **For you:** Measure each part of a cold start. Bring the files close to the GPU before a release, not at the first request. https://blog.jonlu.ca/posts/optimizing-model-load-times
- **comma.ai, which makes a driving assistant for cars, 2026:** The company runs its own 600 GPUs for training and tests in its office. It estimates that it spent about 5 million dollars, and that the same work in the cloud would have cost more than 25 million. Power alone cost 540,112 dollars in 2025. A couple of engineers and technicians built it and look after it. "Especially if your compute or storage needs are fairly consistent" **For you:** Buying can pay off when the machines are busy all year and your own people can repair them. The saving is the company's own estimate, so do the sum with your use, power price and staff. https://blog.comma.ai/datacenter/

Not found: We found no detailed first-hand report about customer-facing batch inference on spot machines with measured losses and savings.

## Patterns in it
- [Continuous Batching](patterns/continuous-batching.md): Lets the GPU work on several requests together. Serving programs for language models add and remove requests while others are still running.
- [Bounded Queue](patterns/bounded-queue.md): Limits how many requests may wait, so that a burst cannot create an endless delay.
- [Load Shedding](patterns/load-shedding.md): Refuses new requests early and clearly when the limit is reached, so that the caller can retry later or elsewhere.
- [Health Check](patterns/health-check.md): Reports ready only after the model is loaded and has answered one test request.
- [Metrics Collection](patterns/metrics-collection.md): Records waiting time, time to the first output, memory for running requests, refusals and finished results.
- [Task Queues](patterns/task-queues.md) (optional): Holds batch work and other work that nobody waits for, so that a machine can stop without losing it.
- [Checkpointing](patterns/checkpointing.md) (optional): Saves progress outside the machine. It is required for long jobs and for machines that the provider may take back.
- [Idempotent Operations](patterns/idempotent-operations.md) (optional): Makes a repeated part of a batch replace its old result instead of adding a second one.
- [Lazy Activation](patterns/lazy-activation.md) (optional): Loads a model at the first request and frees it after a quiet time. The first user waits for the loading.
- [Canary Deployment](patterns/canary-deployment.md) (optional): Sends a small share of requests to a new model, serving program or driver version before all requests.
- [Automated Rollback](patterns/automated-rollback.md) (optional): Returns to the last good version when errors, speed or test answers get worse.
- [Fair Queuing](patterns/fair-queuing.md) (optional): Gives each customer a fair share of the GPU, so that one large order does not block the others.
- [GGUF Quantization](patterns/gguf-quantization.md) (optional): One way to store the numbers of a model with less precision, so that it fits into less memory. Test the quality again afterwards.
- [Autoscaling](patterns/autoscaling.md): Chooses the number of model servers from running or waiting requests, not from GPU use.
- [Scale to Zero](patterns/scale-to-zero.md): Stops the last model server after a quiet time, if the measured cold start fits the users.
- [Model Registry](patterns/model-registry.md): Makes the same version name always mean the same files, so that new and old machines answer alike.

## Related pages
- [Absorb a flood of messages without losing any or blocking normal work](absorb-a-flood-of-messages.md)
- [Shed load under pressure](shed-load-under-pressure.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)

## How it fits together
Our summary, not evidence.
1. Write down the load: requests per minute at the busiest time and at night, length of input and output, the longest wait a user accepts, and the end time of batch work.
2. Plan the memory before renting. Add the size of the model files as loaded, the working memory of all requests that run together, and a reserve. For language models the second part grows with the text length and the number of parallel requests. Read the real numbers from the log at start.
3. Choose a direct call when a person waits for the answer. Use a queue when work takes minutes or can wait. Do not let both share one GPU without a priority, because a batch fills the memory.
4. Fix the version of the model files, the serving program, the driver and the settings together. Copy the files to storage that you control and check their checksum. Do not load "latest", and prefer file formats that cannot run code.
5. Start the server, load the model, send one real test request, and only then report ready. Allow enough time for this in the start check.
6. Measure with your own mix of short and long requests. Raise the number of parallel requests until the wait is too long, then go back one step. This is the capacity of one machine, not the figure from an advertisement.
7. Set the limit for waiting requests from this measurement. Refuse more with a clear status code, and let the client retry with growing pauses.
8. Check who calls and count use in your own backend or a gateway. Limit parallel requests and output length for each customer. Keep the model server off the public internet.
9. Decide about stopping at zero with a measurement of the full cold start: getting a machine, fetching the image, fetching the model, loading and warming up. If this is longer than a user waits, keep one machine running or stop only at known quiet hours.
10. Scale on the number of waiting requests or the measured wait, not on GPU use alone. If answers must come very fast, scale on the number of running requests, because a queue shows the problem too late. A GPU can show 100% use while it does little useful work.
11. For batch work, split the input into parts of a few minutes. Save each result under a fixed key, then mark the part as done. On a restart, skip the finished parts.
12. Use cheaper machines that can be taken away (spot machines) only for work that survives this. Save progress outside the machine, react to the short warning, and allow several regions and GPU types. For users who wait, keep some normal machines too.
13. Release a new version to a small share of requests. Compare speed, errors and answers to a fixed set of test inputs with the old version, and keep the old one ready.
14. Calculate the cost per good result: all machine hours, including start, idle time and failed work, plus storage, network and staff time, divided by the results that passed the check. Compare it with the current price of an API for the same work.
15. Compare renting and buying over the expected life of the hardware. Buying adds power, cooling, space, repairs, spare parts, people and a lower resale value. Buy only for a base load that you have already measured for months, and rent for the peaks.

## What must stay true
- **A request that cannot be served in time is refused, not kept forever.** Without a bounded-queue and load-shedding, waiting work grows faster than the GPU can finish it. Users give up, and the GPU still calculates answers that nobody reads.
- **The machine gets requests only when the model is ready.** Without a real health-check, the first requests reach a server that is still loading. They fail or time out during every scale-up.
- **Each caller receives the answer to its own request, from the model it asked for, and with an honest status.** When batching mixes up answers or hides an error, the caller stores a wrong answer as a good one. Monitoring shows only successes.
- **No finished part exists only on a machine that can disappear.** Without checkpointing outside the machine, one interruption repeats hours of paid work.
- **The same version name always means the same model files and settings.** If the files behind a name change, new machines answer differently from old ones, and nobody can repeat the error.
- **Every bill can be divided by the results that were usable.** A cheap price per hour hides idle time, repeated work and rejected answers.

## Tests worth having
- **Too many long requests:** Send more parallel requests than planned, all with the longest input and output that you allow. Expect: The server does not crash. Some requests are refused quickly with a clear status, and the metrics show why.
- **Cold start:** Remove all machines and stored copies, then send one request. Repeat it with a copy already on the machine. Expect: You know both times. The request waits or gets a clear answer, and the start is not cancelled halfway.
- **Machine taken away:** Stop a machine without warning in the middle of a batch. Expect: Another machine continues from the last saved part. The result count and the total match a run without interruption.
- **One bad request in a batch:** Send good requests, a broken one and requests for two different models at the same moment. Expect: Only the broken one fails. Every other answer matches the answer that the same request gets alone.
- **Silent loss of quality:** Run a fixed set of inputs against each new version, each GPU type and also under full load. Expect: Differences stay within the agreed limit. A worse version does not get more traffic, although its speed and error rate look fine.
- **One hungry customer:** Let one customer send a very large order while others send single requests. Expect: The others stay within their time limit, and the use of each customer is recorded separately.

## vllm-project/vllm
vLLM, a widely used program that serves language models on GPUs. The examples are batching, memory and limits. License: Apache-2.0.

**Limits of this example:** The limits for waiting requests are off unless you set them. vLLM does not separate customers and does not scale machines. The memory method is new, from November 2026, and further fixes followed in November and December, so test your exact version.

**Code and documents:**
- On NVIDIA and AMD GPUs the memory for running requests is set from what is really free after the warm-up. Older advice to choose a lower value by hand no longer fits here, unless another program uses the same GPU. https://github.com/vllm-project/vllm/blob/cd32c411e036/docs/configuration/optimization.md#L29-L36
- When memory is short, running requests are stopped and calculated again. The page lists what to change and which count to watch. https://github.com/vllm-project/vllm/blob/cd32c411e036/docs/configuration/optimization.md#L75-L91
- The limit on requests in progress. The default is no limit. https://github.com/vllm-project/vllm/blob/cd32c411e036/vllm/config/scheduler.py#L130-L141
- Customers must be separated outside the server, with their own instances or a gateway. https://github.com/vllm-project/vllm/blob/cd32c411e036/docs/usage/security.md#L673-L678
- The numbers to watch, such as running requests, memory in use, refusals and time to the first output. https://github.com/vllm-project/vllm/blob/cd32c411e036/docs/design/metrics.md#L26-L41

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-11 (pull request, merged): "When the estimate is too optimistic, the engine runs out of memory at runtime anyway." A guessed reserve wasted memory and still did not prevent crashes. The new method measures after the warm-up. https://github.com/vllm-project/vllm/pull/56492
- 2026-09-08 (pull request, merged): "Admission limits reject requests with HTTP 503, but operators cannot tell from metrics which queue cap fired" A limit alone is not enough. The operator must also see which limit was reached. https://github.com/vllm-project/vllm/pull/55812

## kserve/kserve
KServe, a platform for serving models on Kubernetes, a system that runs programs on a group of machines. The examples are scaling to zero, gradual releases, model files and a separate batching part. License: Apache-2.0.

**Limits of this example:** The start times were measured on one machine without a GPU and with a slow default disk, using files of the size of a model. They show the delivery of files, not the loading of a real model into GPU memory. An open pull request from October 2026 reports that the separate batching part can mix requests for two models. It was still open on 24 December 2026.

**Code and documents:**
- One copy of the service stays on by default. Stopping at zero is a choice. https://github.com/kserve/kserve/blob/cff110d05552/pkg/apis/serving/v1beta1/component.go#L83-L85
- Measured time to deliver the model files and get a first answer in a test without a GPU. For 140 GB it was about 12 seconds with a copy on the machine, and from 39 to 76 minutes without one. Loading a real model into the GPU comes on top. https://github.com/kserve/kserve/blob/cff110d05552/docs/samples/storage/oci-image-volume/README.md#L100-L118
- In the mode built on Knative, a new version gets a set share of requests, and the previous version gets the rest. https://github.com/kserve/kserve/blob/cff110d05552/pkg/controller/v1beta1/inferenceservice/reconcilers/knative/ksvc_reconciler.go#L132-L153
- A batch is sent when it is full or when the longest allowed wait has passed. https://github.com/kserve/kserve/blob/cff110d05552/pkg/batcher/handler.go#L194-L199

**What the authors wrote** (the part after the quote is our reading):
- 2020-12-11 (issue): "The inferenceservice would never be in ready status then even after GPU nodes scaled up" In 2020 the service was stopped after two minutes, while a GPU machine was still starting. A longer start limit in the settings solved it. The limit must be longer than your slowest cold start. https://github.com/kserve/kserve/issues/1247
- 2026-11-07 (pull request, merged): "With the batcher enabled, a client always gets HTTP 200, even when the predictor fails." The batching part hid errors from clients and from monitoring until December 2026. https://github.com/kserve/kserve/pull/6571
- 2026-10-25 (pull request, still open): "each client silently gets predictions from a model it did not call" The author reports a mix-up when requests for two models arrive close together, and adds a test for it. https://github.com/kserve/kserve/pull/6475

## skypilot-org/skypilot
SkyPilot, a program that starts GPU jobs and services at many cloud providers. The examples are long jobs on machines that can be taken away. License: Apache-2.0.

**Limits of this example:** SkyPilot starts the job again, but your program must save and load its own progress. An issue reports that the default strategy does not avoid the region of the last interruption, as its description says. It was closed automatically for lack of activity, without a merged fix that we could find, and the condition it names is still in the code we read.

**Code and documents:**
- Automatic restart helps only if progress is saved outside the machine. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/docs/source/examples/managed-jobs.rst#L214
- The program looks for saved progress at every start, not only after a known failure. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/docs/source/reference/training-guide.rst#L251-L254
- A machine can stop while it is saving, so an older saved state must still exist. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/docs/source/reference/training-guide.rst#L270-L271
- For services, normal machines can replace cheap ones that are missing. Only machines that are ready are counted. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/sky/serve/autoscalers.py#L1061-L1073
- One machine stays on while work is still waiting in the queue. https://github.com/skypilot-org/skypilot/blob/cd13263bd760/sky/serve/autoscalers.py#L1177-L1183

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-13 (pull request, merged): "the preempted cluster can always be relaunched in the same region, but the duration of the new instance is very short" A user kept losing machines in the same region, because the old method tried that region again first. The new default tries another region first. https://github.com/skypilot-org/skypilot/pull/2234
- 2026-07-02 (issue): "a spot preemption does **not** cause recovery to skip the preempted region" A user found that the behaviour differs from the description. Test an interruption yourself. https://github.com/skypilot-org/skypilot/issues/10021
- 2026-01-30 (pull request, merged): "It could cause some loss of files." Stopping a machine did not wait for files that were still being copied to storage. The pull request adds an option that waits. https://github.com/skypilot-org/skypilot/pull/8753

## immich-app/immich
Immich, a photo library that people run on their own server. One small container runs its models for search and faces. License: AGPL-3.0.

**Limits of this example:** This is a different choice for a home or small office server, where memory matters more than the first wait. It has no access control of its own and does not share work between several machines, so it must stay on a private network.

**Code and documents:**
- After a quiet time the worker process ends itself, which gives all its memory back. The web server program Gunicorn runs the workers. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/main.py#L254-L260
- The quiet time is 300 seconds by default, with one worker process. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/config.py#L61-L63
- A lock stops two first requests from loading the same model twice. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/models/base.py#L78-L88
- Model files are fetched with a named revision from the project's own storage. https://github.com/immich-app/immich/blob/85f70ad871b6/machine-learning/immich_ml/models/base.py#L68-L74
- The project says plainly that this server must not be open to others. https://github.com/immich-app/immich/blob/85f70ad871b6/docs/docs/guides/remote-machine-learning.md#L12

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-19 (pull request, closed without a merge on GitHub, comment): "A lighter solution may be more appropriate." The author tried a larger serving system, Ray Serve, and closed the pull request because it did not fully solve the memory problem and added others. https://github.com/immich-app/immich/pull/2758#issuecomment-1642689697
- 2023-07-19 (pull request, merged): "much of the memory remains allocated after this as the underlying runtimes are not affected by Python's garbage collection" Removing a model inside the program did not free its memory. Ending the process did. https://github.com/immich-app/immich/pull/3340

## Lessons
- Measure the busy time of your GPU before you compare prices. It often matters more than the price per hour.
- Memory for running requests, not only the size of the model, sets how many users one GPU can serve.
- Put a limit on waiting work from the first day. In vLLM you must turn it on yourself.
- Scaling to zero saves money only if the full cold start fits your users. Keep model files close to the GPU before you try faster code.
- Practise losing a machine. Reading that a tool recovers by itself is not a test.
- Batching code can fail without an error message. Compare batched answers with single ones, and pass errors on.
- Good speed does not prove good answers. Run a fixed set of inputs all the time, also after changes to drivers and routing.

## What this does not show
['None of these projects shows limits, bills and quality checks for paying customers from end to end.', 'No example shows a full cold start with a real large model on a GPU. Measure your own.', 'We do not explain how to split a model that is too large for one GPU over several GPUs or machines.', 'No example compares bought and rented hardware. The team reports on this page do so for single companies.', 'We read code and documents. We did not run a GPU test for this page.']

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/run-models-on-your-own-gpus/
