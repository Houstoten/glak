# Responsive Design

Serve one page whose layout adapts to the width available, so that phones, tablets, large screens and zoomed windows all get usable content from the same code.

Also called: Responsive Web Design, RWD, Mobile-First Design, Breakpoints, Media Queries, Container Queries

## In a real project: discourse/discourse
Discourse, forum software used on phones and computers.

- What it does: Styles are written for narrow screens first and then changed for wider ones. All widths come from one short list, and there is a separate helper for parts that react to their container.
- Limits: Discourse still sends some old separate mobile or desktop styles, now chosen by width, so that existing themes keep working. A new application needs only the shared list of widths.
- The rule and the shared list of widths, given in rem. https://github.com/discourse/discourse/blob/6693a3b5545d/docs/developer-guides/docs/03-code-internals/29-designing-for-responsive-widths.md#L9-L18
- Before, the browser's name decided between two layouts. The project now calls that way deprecated. https://github.com/discourse/discourse/blob/6693a3b5545d/docs/developer-guides/docs/03-code-internals/28-designing-for-devices.md#L51-L55
- 2025-05-22 (pull request, merged): "user-agent-based mobile/desktop detection will be replaced with viewport-width logic" The change began as an experimental setting and became the default four months later. https://github.com/discourse/discourse/pull/32859
- 2025-12-10 (commit): "they change in real-time as the browser window is resized across the 640px threshold" A cost of the move. Old JavaScript expected that a page is mobile or desktop for its whole life, and crashed when the window was resized. https://github.com/discourse/discourse/commit/b109922acdca

## Problem
People open the same address on a phone, a wide monitor and a window at half width. A fixed layout forces them to zoom or scroll sideways. A separate mobile site or a check of the device name creates two versions that slowly differ, and the check guesses wrong for tablets, foldable phones and resized windows.

## How it works
Let the content decide. Start with a single column that works on a narrow screen, and use flexible sizes, flexbox and grid so that most of the layout adapts without conditions. Where the content starts to look bad at a larger width, add a breakpoint, which is a media query that changes the layout from that width on. Use a small shared list of breakpoints. A component that appears in both a wide page and a narrow sidebar should respond to its container with a container query. The page declares width=device-width, or phones show a small desktop page.

## Fits when
- Any public website or web application that people may open on a phone
- An old separate mobile version costs double work

## Leave it out when
- Simple text and forms; normal HTML with a maximum width and flexible images may need no breakpoint at all
- The phone users do a different job from the desk users; design a separate screen or app for that job
- An internal tool on known large screens. Still keep it usable at high zoom

## Costs
- Wide tables, editors and dashboards need their own small-screen design
- Hidden parts are still downloaded, so layout alone does not make a phone page fast
