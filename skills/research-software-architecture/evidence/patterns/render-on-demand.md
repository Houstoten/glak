# Render on Demand

Draw a new picture only when something in it changed, instead of on every refresh of the screen, so that a still picture costs nothing.

Also called: Dirty Flag Rendering, Explicit Rendering, Request Render Mode, Invalidate and Redraw, Draw Only When Something Changed

## Seen in these pages
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Draws a new picture only when something changed. A still scene then costs nothing.

## In a real project: CesiumGS/cesium
CesiumJS, a library for 3D globes and maps in the browser.

- What it does: A mode in which the scene is drawn only after a request, a camera movement or enough passed time.
- Limits: It is off by default. Changes by the application need a call, and some kinds of objects did not follow it reliably.
- One place decides if a picture is needed. Reasons are a request, a moved camera, some settings and enough passed time. https://github.com/CesiumGS/cesium/blob/27d026f47c8b/packages/engine/Source/Scene/Scene.js#L4659-L4676
- The application asks for a picture with one short call that only sets a mark. https://github.com/CesiumGS/cesium/blob/27d026f47c8b/packages/engine/Source/Scene/Scene.js#L4750-L4752
- 2024-03-06 (pull request, state unknown): "there is an infinite rendering loop that breaks requestRenderMode" Objects reported that they were ready on every frame, and each report asked for a picture. The saving was gone without any error. https://github.com/CesiumGS/cesium/pull/11855
- 2025-03-31 (issue): "Changing the color is still functional, but changing the thickness is not." Years after the mode was added, some kinds of change still did not ask for a picture. Plan a test for each kind of change. https://github.com/CesiumGS/cesium/issues/12543

## In a real project: pmndrs/react-three-fiber
A layer that describes three.js scenes with React components.

- What it does: In demand mode, each view has a number of requested frames. The loop ends when no view needs one.
- Limits: A movement must ask for its next picture itself. The mode must be turned on.
- In demand mode a view is drawn only while it has requested frames left. https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415/packages/fiber/src/core/loop.ts#L100-L107
- The loop ends completely when no view needs a picture. https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415/packages/fiber/src/core/loop.ts#L115-L123
- 2026-09-30 (pull request, state unknown): "removing an object from the scene doesn't request a new frame, so it stays on screen until something else invalidates" Adding worked and removing did not. A missed reason looks like a random fault, because any movement of the camera hides it. https://github.com/pmndrs/react-three-fiber/pull/3976
- 2026-09-30 (pull request, state unknown): "four times the pixels the screen can show going 2× → 1×" The pixel ratio can change without a new size, when a window moves to another screen. Listen for it. https://github.com/pmndrs/react-three-fiber/pull/3959

## Problem
Examples for 3D and canvas start a loop that draws 60 times a second. That is right for a game. A map, a product viewer, a diagram or an editor stands still most of the time, but the loop draws the same picture again and again. The fan runs, the battery gets empty, and the rest of the page has less time.

## How it works
Keep a mark that says "the picture is old". Everything that changes the picture sets the mark through one function, which also starts the loop if it rests. The loop draws while the mark is set or a movement is running, and stops when both are over. A movement asks for the next picture by itself until it has arrived. Usual reasons are the camera, input, a new size, a loaded file or font, a changed theme, a restored graphics context and any change of data. The same idea works for expensive parts of the picture, for example a shadow that is drawn again only if something moved.

## Fits when
- The picture is mostly still, such as a viewer, map, editor, chart or diagram
- The page is open for hours or used on battery
- Several drawings are on one page

## Leave it out when
- Something in view moves all the time. Then limit the frame rate or stop it after some time without input
- The browser draws it already, such as HTML, SVG or CSS
- It is a game with a simulation that runs in each step

## Costs
- A missed reason is a visible fault that appears only sometimes and disappears when you move the mouse
- One reason that comes on every frame makes the saving disappear without a sign
- The first picture after a rest can take a little longer

## Instead of it
- [Throttle](throttle.md): Something moves all the time, and fewer pictures a second are enough.

## Needs
- [Pause When Out of View](pause-when-out-of-view.md): A movement that never ends still draws when nobody can see it.

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Pause When Out of View](pause-when-out-of-view.md), [Reduced Motion and a Pause Button](reduced-motion.md)
