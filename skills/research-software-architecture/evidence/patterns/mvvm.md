# Model-View-ViewModel

Put the state and behaviour of a screen into a view model without user interface code. The view shows that state and passes on what the user does.

Also called: MVVM, ViewModel, View Model, Presentation Model, State Holder

## Seen in these pages
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Holds the state of a screen outside the drawing code, so that it can be tested and is changed in one place.

## In a real project: bitwarden/android
Bitwarden's password manager and authenticator apps for Android.

- What it does: Every screen has a view model with one state object. The screen sends actions, and one function handles them in order and changes the state.
- Limits: This is stricter than plain MVVM. The view cannot set values directly, and slow work must come back as another action. A small screen needs the same files.
- The written rule, and the files that each screen has. https://github.com/bitwarden/android/blob/a75141960e84/docs/ARCHITECTURE.md#L98-L104
- Others can read the state but not change it. All actions go through one queue. https://github.com/bitwarden/android/blob/a75141960e84/ui/src/main/kotlin/com/bitwarden/ui/platform/base/BaseViewModel.kt#L25-L69

## Problem
Code for a screen often mixes drawing, loading data and deciding what a button does. Such code can be tested only by starting the user interface. On phones it also loses its data when the screen is rebuilt, for example after the device is turned.

## How it works
Use three parts. The model is the data and business code, such as repositories. The view model holds everything one screen needs: the loaded items, "loading", an error message, whether a button is active. It offers this as state that can be observed, meaning that others are told when it changes, and it has methods such as save or retry. The view draws the state and calls the methods. The view knows the view model. The view model does not know the view. In .NET, data binding connects the two. On Android, a Compose screen collects a state flow. In SwiftUI, a view watches an observable object.

## Fits when
- Android, iOS, .NET MAUI, WPF or similar apps whose screens load data and react to input
- Screen logic needs tests that run fast

## Leave it out when
- The screen only shows data or has one local switch; keep the state in the view itself
- Pages are rendered on the server; use model-view-controller
- A web app uses React; hooks-pattern does the same job there

## Costs
- More classes and mapping code, also for simple screens
- A view model without limits collects business rules and grows very large
- Subscriptions that are not ended cause memory leaks

## Instead of it
- [Model-View-Controller](model-view-controller.md): Take it when the server renders the pages. Each request builds a new page, so no screen state lives on.
- [Hooks Pattern](hooks-pattern.md): Take it in React. A custom hook holds the state and actions of a screen.
- [Redux (Centralized Store)](redux.md): Centralize application state into a single immutable store mutated exclusively through dispatched actions processed by pure reducers, producing predictable and reproducible state transitions.

## Often used together in the pages
[Feature-First Organization](feature-first-organization.md), [Modular Monolith](modular-monolith.md), [Offline-First Architecture](offline-first.md), [Repository](repository.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [API Versioning](api-versioning.md)
