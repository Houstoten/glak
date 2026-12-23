# Feature-First Organization

Put all code of one feature into one folder or module, instead of one folder for each technical kind such as controllers, models and views.

Also called: Package by Feature, Feature Folders, Folder by Feature, Feature-Based Structure, Feature Modules, Vertical Slice Architecture

## Seen in these pages
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): The choice of separate modules by feature, so that people can work on different features at the same time.

## In a real project: thunderbird/thunderbird-android
Thunderbird and K-9 Mail for Android, two email apps from one codebase.

- What it does: Build modules named after features, such as account, search and onboarding, beside core modules for shared basics. Older code stays under "legacy" and is moved over time.
- Limits: Many features are split again into a public and a private module. That suits two apps with a long history. A small app needs only folders, and the authors name the extra setup work as a cost.
- What belongs in a feature module and what in a core module. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/docs/engineering/adr/0007-project-structure.md#L22-L25
- The list of modules reads like a list of what the app does. https://github.com/thunderbird/thunderbird-android/blob/fb74f0127de2/settings.gradle.kts#L163-L188
- 2024-05-17 (pull request, merged): "This is a first draft of the ADR for our project structure" The structure was discussed and written as a decision record. The reasons are in the record, not in this text. https://github.com/thunderbird/thunderbird-android/pull/7829

## Problem
In a project with folders for controllers, services, models and tests, one small change touches a file in each of them. The folders grow to hundreds of files that have only their type in common. It is hard to see what the product does, which code can be deleted with a feature, and who owns it.

## How it works
Make the first level of folders the areas of the product, such as orders, search and billing. Each folder holds what that feature needs: screens or handlers, logic, data access and tests. Inside a large feature, sort by technical kind again. Code that belongs to no feature, such as buttons, date functions or the database connection, goes into a small shared part. Features may use the shared part, and the shared part never uses a feature. If one feature needs another, it uses a small public file or interface. The application part at the top joins the features. With folders this is a naming rule.

## Fits when
- The application has several clear areas and keeps growing
- Several people or teams work on different areas at the same time
- A frontend or mobile app has many screens

## Leave it out when
- The project is small, or the framework gives a standard structure that still works; keep that
- The project is a library or tool with one purpose; sort it by technical part
- The areas are not known yet; wait until two or three real features show them

## Costs
- Some code fits two features, and someone must decide
- The shared part can grow into a second pile of unrelated code
- Folders alone do not stop features from using each other's private files

## Instead of it
- [Layered Architecture](layered-architecture.md): Take it for the top level when the program is small or has one purpose. Inside a feature, layers are still useful.

## Often used together in the pages
[Modular Monolith](modular-monolith.md), [Model-View-ViewModel](mvvm.md), [Offline-First Architecture](offline-first.md), [Repository](repository.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [API Versioning](api-versioning.md)
