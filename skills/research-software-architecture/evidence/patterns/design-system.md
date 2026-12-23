# Design System

Give all screens one set of named style values, tested interface components and rules for using them, so that they look and behave alike and a change is made once.

Also called: Component Library, UI Kit, Design Tokens, Shared UI Components, Style Guide, Theme

## In a real project: grafana/grafana
Grafana, a dashboard application with several themes and many plugins from other authors.

- What it does: Spacing, colours and corner sizes are named values in one theme, and shared components are in the package @grafana/ui. A lint rule reports corner sizes that are typed by hand.
- Limits: Plugins depend on these names, so Grafana must keep them stable. One application without plugins can rename a token in one commit.
- Thirteen allowed spacing steps, from 0 to 80 pixels. The comment warns plugins that must run on older versions. https://github.com/grafana/grafana/blob/afa73bbc3b76/packages/grafana-data/src/themes/createSpacing.ts#L82-L97
- The rule and its reason, which is consistency. https://github.com/grafana/grafana/blob/afa73bbc3b76/packages/grafana-eslint-rules/README.md#L23-L29
- 2023-07-07 (pull request, merged): "To encourage devs to use `tokens` instead of custom values." The tokens existed, but people still typed their own values. An automatic check was added for one kind of value. https://github.com/grafana/grafana/pull/71187

## Problem
Each screen is built with its own colours, spacing and buttons. After some years there are twelve greys and five dialogs, and only some of them work with a keyboard. A dark theme or a new brand means editing hundreds of files. Designers and developers use different names for the same thing.

## How it works
Keep three things together. Design tokens are named values for colour, spacing, type and shape, such as "text secondary" or "spacing 2". Components such as button, field and dialog are built only from tokens and already handle focus, keyboard, errors and loading. Written guidance says when to use each one. Product code uses the components and tokens, not raw values. A theme replaces the values behind the names. Most teams start from an existing library and add their own tokens. They write their own component only when the library has none that fits.

## Fits when
- Several people or teams build screens for the same product or brand
- The product needs themes, or must meet accessibility rules on every screen

## Leave it out when
- One small application; use a ready component library with its theme settings, and no package or documentation site of your own
- The product still changes its look every week. Wait until parts repeat
- Nobody has time to maintain it after the first version

## Costs
- Somebody must own it, answer questions, and handle breaking changes
- A change to a shared component can break screens that its author has never seen
- Components collect options for special cases until they are hard to use

## Needs
- [Component-Based Architecture](component-based-architecture.md): The shared buttons, fields and dialogs are components. Without them only a list of style values is left.
