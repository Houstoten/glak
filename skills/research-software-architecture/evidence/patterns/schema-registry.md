# Schema Registry

Keep the versions of all message formats in one shared service that rejects incompatible changes, so that producers and consumers of a topic can be released at different times.

Also called: Event Schema Registry, Kafka Schema Registry, Avro Schema Registry, Message Schema Versioning

## In a real project: datahub-project/datahub
DataHub, a catalog in which companies find and describe their data. Its services exchange Avro messages through Kafka.

- What it does: The installer selects a Kafka schema registry, the one from AWS, or a small one inside DataHub. The internal one speaks the same HTTP interface, so a separate registry service is not needed.
- Limits: The internal registry knows only DataHub's own topics. A request to register a schema returns the existing id and stores nothing, so it is not a registry for other teams.
- The choice between the registries is one setting. https://github.com/datahub-project/datahub/blob/26d1052c9b50/metadata-service/configuration/src/main/resources/application.yaml#L1785-L1787
- Registration in the internal registry only looks up the id of a known topic. https://github.com/datahub-project/datahub/blob/26d1052c9b50/metadata-service/schema-registry-servlet/src/main/java/io/datahubproject/openapi/schema/registry/SchemaRegistryController.java#L632-L641
- 2025-08-21 (pull request, merged): "the internal schema registry could not handle both legacy V1 schemas and current schemas simultaneously" It kept one version for each topic. After an upgrade, old messages could not be read and could block the consumer. Keeping old versions is the central job of a registry. https://github.com/datahub-project/datahub/pull/14479
- 2024-01-23 (pull request, merged): "need the Schema Registry to be up and ready before they start consuming" The registry is a dependency at start. The consumers now wait for it. https://github.com/datahub-project/datahub/pull/9699

## Problem
A broker stores bytes and does not know what they mean. The orders team renames a field, and the tests of its own service pass. An hour later three other services cannot read the topic. The old messages are still in the topic too, so new code meets both forms.

## How it works
Describe each message format in a schema language such as Avro, Protobuf or JSON Schema, and store its versions in a registry, usually one list of versions for each topic. A new version is accepted only if it is compatible with earlier ones under a chosen rule. The producer sends a short schema id with each message. The consumer gets the schema for this id from the registry, keeps it in memory, and decodes the message. The rule decides who is released first. With backward compatibility, new readers can read old data, so consumers are updated before producers.

## Fits when
- Several teams or services read the same topics and are released separately
- Messages stay in the topic for long and are read again later
- You use Avro, or already run Kafka with connectors that expect a registry

## Leave it out when
- One team owns all producers and consumers; keep the schemas in a shared package or repository and check changes in CI
- Services talk by HTTP or gRPC; an OpenAPI or .proto file with a check for breaking changes does this job
- Messages live for seconds inside one application

## Costs
- It is one more service to run, back up and secure. New or restarted clients need it
- It checks the form of the data, not the meaning. A price that changes from euros to cents passes
- Teams must learn the exact compatibility rules of their format
