# Adaptive Quality

Measure how long pictures really take on this device, and lower the quality in steps until movement is fluent, so that one page works on a strong computer and on an old phone.

Also called: Dynamic Resolution, Dynamic Render Scaling, Quality Levels, Adaptive Pixel Ratio, Graceful Visual Degradation

## Seen in these pages
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Measures real frame times and lowers the number of pixels, the shadow or the details on slow devices.

## In a real project: google/model-viewer
An HTML element from Google that shows one 3D model in a page.

- What it does: Seven steps of resolution, chosen from a smooth average of frame times, and one last picture in full resolution when movement ends.
- Limits: By default it goes down only three steps, to half the width and height. It starts to act at 60 ms for a picture, which is far from fluent.
- A smooth average decides. The limits for down and up are 60 and 40 ms, so the steps do not change back and forth. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/Renderer.ts#L299-L319
- When the model stops, one last picture is drawn in full resolution, and then nothing. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/Renderer.ts#L321-L331
- 2020-05-28 (pull request, state unknown): "we now detect dropped frames and scale down the rendering appropriately to maintain framerate" The first version measured frames and chose the resolution from them. The same change found that a part without movement was drawn for nothing. https://github.com/google/model-viewer/pull/1227
- 2022-08-30 (pull request, state unknown): "Now we only measure performance while we're rendering." Two years later the measurement had to be repaired. Slow frames from other causes had lowered the sharpness, and it sometimes never came back. https://github.com/google/model-viewer/pull/3752

## Problem
A 3D scene is fluent on the computer of its author and jerks on a phone of a visitor. The name of the device or browser does not tell how fast it is, and it can change while the page is open, for example when a phone gets warm. Low quality for everybody looks poor, and high quality for everybody is too slow for some.

## How it works
Define a few levels, sorted by how much time they save for how little loss. The number of pixels is usually first, because half the pixel ratio means a quarter of the pixels. Others are the size and rate of shadows, effects, distance and the number of small things. Measure the time between pictures over a short period, and only while you are drawing. If it is too long, go one level down and measure again. Go up only with a clear distance between the two limits, or not at all in this visit, so that the picture does not switch back and forth.

## Fits when
- Drawing is a large part of the work, and visitors have very different devices
- Movement matters more than sharpness while something moves

## Leave it out when
- The scene is slow everywhere. Remove the waste first, for example with draw-call-batching
- The picture is still. Draw it once in full quality
- Every picture must be exact, such as for measuring or printing

## Costs
- Changes of quality can be visible
- The page looks different on each device, which makes fault reports harder to repeat
- A wrong measurement lowers the quality without need

## Instead of it
- [Draw Call Batching](draw-call-batching.md): The processor gives too many orders. Fewer pixels would not help.

## Needs
- [Hysteresis](hysteresis.md): With one limit the quality switches back and forth.

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Pause When Out of View](pause-when-out-of-view.md), [Reduced Motion and a Pause Button](reduced-motion.md)
