# Show a 3D scene in a web page and keep it light

Put a 3D model, map, product viewer or explaining scene into a web page with WebGL or WebGPU. It must be fluent on an ordinary phone, quiet on a laptop when nothing moves, and must not take much memory.

## In short

**Usual way:** The usual advice is the same in the three.js manual, the React Three Fiber guide and the browser documentation. Use few draw calls, share materials, limit the pixel ratio, count texture memory, and draw only when something changed if the scene is mostly still. The examples of most libraries still draw all the time, so many pages keep that loop without a decision. The limits that people name for draw calls, from about 100 to 1,000, are rules of thumb and not measurements for your scene.

**Simpler option:** Show a still picture and a button that loads the 3D view. For one model use a finished viewer element. If you write your own scene, start with three rules that cost little work: draw only when something changed, limit the pixel ratio to 2, and share materials. Measure after that. Many scenes need nothing more.

**Too much when:** Nobody needs to turn the object. Use a picture, or a short video of a turning object. You show one ordinary model. Use a finished viewer element, such as model-viewer, which already does most of this.

**Traps:**
- **Nothing is drawn while the scene is still, out of view or in a hidden tab.** The page uses the battery for hours to draw the same picture.
- **The number of draw calls does not grow with every new object of a known kind.** The scene is fine with ten objects and jerks with a thousand.
- **Every change that can be seen leads to a new picture.** An object is removed and stays on the screen until somebody moves the camera.
- **The page can be read and used before the scene is ready, and also if 3D is not available.** The visitor sees an empty box.

**Try first:** Open the page, wait until movement ends, and count the pictures drawn in ten seconds. Expect: The count is 0. The processor use of the tab is close to 0.

**Sources:**
- three.js manual, rendering on demand: "In that case rendering continuously is a waste of the devices power" https://threejs.org/manual/pages/rendering-on-demand.html
- Cesium, the company behind the 3D globe library CesiumJS, 2018: The globe was drawn all the time, also when nobody touched it. The new mode draws only after a change. The numbers are from one laptop. https://cesium.com/blog/2018/01/24/cesium-scene-rendering-performance/
- CesiumGS/cesium: One place decides if a picture is needed. Reasons are a request, a moved camera, some settings and enough passed time. https://github.com/CesiumGS/cesium/blob/27d026f47c8b/packages/engine/Source/Scene/Scene.js#L4659-L4676
- google/model-viewer: A smooth average decides. The limits for down and up are 60 and 40 ms, so the steps do not change back and forth. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/Renderer.ts#L299-L319
- pmndrs/react-three-fiber: In demand mode a view is drawn only while it has requested frames left. https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415/packages/fiber/src/core/loop.ts#L100-L107

## Fits when
- A page gets a 3D model, a product viewer, a globe, a configurator or an interactive 3D diagram.
- An existing three.js or WebGL scene is slow, makes the fan loud, drains the battery or crashes on phones.
- You must choose between merged geometry, instances, levels of detail and lower resolution.

## Too much when
- Nobody needs to turn the object. Use a picture, or a short video of a turning object.
- You show one ordinary model. Use a finished viewer element, such as model-viewer, which already does most of this.
- It is a game. Movement never stops there, and an engine with its own tools is the better start.

## Simpler option
Show a still picture and a button that loads the 3D view. For one model use a finished viewer element. If you write your own scene, start with three rules that cost little work: draw only when something changed, limit the pixel ratio to 2, and share materials. Measure after that. Many scenes need nothing more.

## What most teams do
The usual advice is the same in the three.js manual, the React Three Fiber guide and the browser documentation. Use few draw calls, share materials, limit the pixel ratio, count texture memory, and draw only when something changed if the scene is mostly still. The examples of most libraries still draw all the time, so many pages keep that loop without a decision. The limits that people name for draw calls, from about 100 to 1,000, are rules of thumb and not measurements for your scene.

**The examples below:** CesiumJS and React Three Fiber offer drawing on demand, but it must be turned on. model-viewer does it by default, which is the better choice for a viewer. The batch in three.js is newer than the usual ways, which are merged geometry and instances.
- three.js manual, rendering on demand (official docs): "In that case rendering continuously is a waste of the devices power" A loop that draws all the time fits scenes that move all the time. Others should draw on a change. https://threejs.org/manual/pages/rendering-on-demand.html
- three.js manual, optimize lots of objects (official docs): "Merging geometry is a common optimization technique." The example joins about 19,000 boxes. The price is that a single part can no longer be moved easily. https://threejs.org/manual/pages/optimize-lots-of-objects.html
- React Three Fiber, scaling performance (official docs): "no more than 1000 as the very maximum, and optimally a few hundred or less" A rule of thumb for draw calls. The page also shows instances, levels of detail and a lower pixel ratio while something moves. https://r3f.docs.pmnd.rs/advanced/scaling-performance
- MDN, WebGL best practices (official docs): "draw calls into fewer, larger draw calls will generally improve performance" The browser documentation recommends batches, careful use of graphics memory and a smaller drawing area if needed. https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices
- three.js manual, textures (official docs): "bytes of memory" Memory depends on width and height, about 4 bytes for each pixel and a third more for the smaller versions. A small file can need much memory. https://threejs.org/manual/pages/textures.html
- three.js manual, cleanup (official docs): "three.js can not automatically clean these resources up" Geometries, textures and materials must be freed by your program. https://threejs.org/manual/pages/cleanup.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cesium, the company behind the 3D globe library CesiumJS, 2018:** The globe was drawn all the time, also when nobody touched it. The new mode draws only after a change. The numbers are from one laptop. "CPU usage in an idle Cesium scene averaged 25.1%, but after enabling the performance improvement, it now averages 3.0%." **For you:** For a scene that is often still, the largest saving is not to draw. The author sells something here: The post describes the company's own library, which is free. https://cesium.com/blog/2018/01/24/cesium-scene-rendering-performance/
- **GitHub, about the 3D globe on its home page, 2020:** About 12,000 small circles are drawn as instances of one shape. Four quality levels lower the pixel ratio, the checks under the pointer and the number of circles. Smoothing of edges is off, and a glow hides the rough edge. "if we fail to maintain 55.5 FPS over the last 50 frames we start to degrade the quality of the scene" **For you:** Plan the levels as part of the design, and let the measured frame rate choose. https://github.blog/engineering/engineering-principles/how-we-built-the-github-globe/
- **The maker of BrickPlay, a small product with 3D building instructions, 2026:** Part by part, the model needed about 5,100 draw calls and 28 to 31 ms of processor time for a frame on a strong desktop. Fully merged it needed about 100 calls and 3.5 ms, but 146 MB more memory. For phones, common parts are now instances and only rare parts are merged, with 250 to 290 calls and about 5 ms. "The catch is memory. Baking copies the geometry of every part." **For you:** Merge or instance is not one decision for the whole scene. Choose by the number of copies and set a memory limit for each device. The author sells something here: The author describes their own product, and the numbers are their own measurements. https://dev.to/kastomiko/5100-draw-calls-to-270-3d-building-instructions-for-a-1689-part-brick-model-on-a-phone-4bne

Not found: We found no company report that measured the battery of a phone before and after such a change, and no neutral comparison of merged geometry, instances and batches on the same scene.

## Patterns in it
- [Render on Demand](patterns/render-on-demand.md): Draws a new picture only when something changed. A still scene then costs nothing.
- [Draw Call Batching](patterns/draw-call-batching.md): Joins many objects into few orders for the graphics chip. Needed as soon as the scene has more than some hundred objects.
- [Pause When Out of View](patterns/pause-when-out-of-view.md): Stops the loop when the scene is scrolled away or the tab is hidden.
- [Adaptive Quality](patterns/adaptive-quality.md) (optional): Measures real frame times and lowers the number of pixels, the shadow or the details on slow devices.
- [Reduced Motion and a Pause Button](patterns/reduced-motion.md): Shows a still scene, or cuts instead of camera flights, to people who asked for less movement.
- [Code Splitting](patterns/code-splitting.md) (optional): Loads the 3D library and the model after the text of the page.
- [Image Optimization](patterns/image-optimization.md) (optional): Delivers a still picture of the scene. It is shown first and stays if 3D is not available.
- [Lazy Activation](patterns/lazy-activation.md) (optional): Creates the scene only when it comes near the view.
- [Visual Regression Testing](patterns/visual-regression-testing.md) (optional): Compares pictures before and after each optimization, with a fixed time and camera.
- [Metrics Collection](patterns/metrics-collection.md) (optional): Reports quality level and frame time of real visitors.

## Related pages
- [Animate a web page without slowing it down](animate-a-web-page-without-slowing-it.md)
- [Make a web application load faster and keep it fast](cut-load-time-and-bundle-size.md)
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md)

## How it fits together
Our summary, not evidence.
1. Decide first what the scene must show, and build the still version. It is the first picture, the fallback and the version for reduced motion.
2. Measure before you optimize. Count draw calls, triangles, textures and the script time of a frame. Do it on a real phone or with a slowed processor. Also measure the page at rest, because most viewers rest most of the time.
3. Find the limit. Make the canvas four times smaller. If the frame gets much faster, pixels are the limit: lower the pixel ratio, shadows and effects. If not, orders or your own script are the limit: batch and simplify.
4. Draw on demand. One function asks for a picture, and the loop ends when nothing moves. Do this first. It is little work and brings the most for a scene that is mostly still.
5. Reduce draw calls. Share materials, merge what never moves, and use instances for copies. For different shapes that move, put all shapes into one buffer and their matrices into a small texture. Keep one batch for each place, so that parts outside the picture can be skipped.
6. Look at the shadow separately. It draws the scene a second time, and a shadow from a lamp in all directions even six times. Use one light with a shadow, fit its view closely to the model, and draw it again only if an object moved. Turning the camera does not change it.
7. Count texture memory from width and height, not from the size of the file. An ordinary texture needs about width times height times 4 bytes, and a third more with its smaller versions. A shadow map of 4096 by 4096 needs 64 MB or more. Use the size that the screen can show, one channel for black and white prints, and compressed formats for photographs.
8. Limit pixels. Use a pixel ratio of at most 2 and a highest number of pixels for very large screens. Limit the rate to about 60 pictures a second. On a fast screen this halves the work, and few people notice it in a calm scene.
9. Reduce your own script. Animate only objects in view, turn off automatic matrix updates for still objects, test clicks against simple boxes, and create no new objects in each frame.
10. Then add quality levels for slow devices. Measure frame time while something moves, go down in steps, and take a step back that did not help.
11. Load the scene after the text. Compress the model, wait for fonts before you draw letters into textures, and upload each texture once.
12. Free memory that you no longer need. The library cannot do it for you. Handle a lost graphics context, which happens on phones, and draw again when it returns.
13. Compare pictures before and after each step. An optimization that changes the picture is a design decision, not only a technical one.

## What must stay true
- **Nothing is drawn while the scene is still, out of view or in a hidden tab.** The page uses the battery for hours to draw the same picture.
- **The number of draw calls does not grow with every new object of a known kind.** The scene is fine with ten objects and jerks with a thousand.
- **Every change that can be seen leads to a new picture.** An object is removed and stays on the screen until somebody moves the camera.
- **The page can be read and used before the scene is ready, and also if 3D is not available.** The visitor sees an empty box.
- **Quality falls only because of slow drawing, and comes back when the scene rests.** The picture stays blurred on a fast computer because another script was slow once.

## Tests worth having
- **At rest:** Open the page, wait until movement ends, and count the pictures drawn in ten seconds. Expect: The count is 0. The processor use of the tab is close to 0.
- **Each kind of change:** Add, remove, hide and colour an object, change the size, the theme and the screen, all without moving the camera. Expect: The screen shows each change at once.
- **Ten times more objects:** Fill the scene with ten times the usual objects. Expect: Draw calls stay nearly the same. The time for a frame grows much less than ten times.
- **Slow device:** Draw with a slowed processor, and once with drawing in software. Expect: The scene lowers its quality within a few seconds. In the test with a slow processor it does not stay blurred if that did not help.
- **Lost graphics context:** Use the WEBGL_lose_context extension to lose and restore the context. Expect: The scene returns with all textures and without a reload.
- **Open and close many times:** Open and close the view 30 times and look at the number of geometries and textures. Expect: The numbers return to the start value.

## CesiumGS/cesium
CesiumJS, a library for 3D globes and maps in the browser. We look at its mode that draws only when needed. License: Apache-2.0.

**Limits of this example:** The mode is off by default, so many applications draw all the time without need. The library notices its own changes, such as the camera or loaded map tiles. Changes by the application need a call, and for some kinds of objects even that was not reliable.

**Code and documents:**
- One place decides if a picture is needed. Reasons are a request, a moved camera, some settings and enough passed time. https://github.com/CesiumGS/cesium/blob/27d026f47c8b/packages/engine/Source/Scene/Scene.js#L4659-L4676
- The application asks for a picture with one short call that only sets a mark. https://github.com/CesiumGS/cesium/blob/27d026f47c8b/packages/engine/Source/Scene/Scene.js#L4750-L4752

**What the authors wrote** (the part after the quote is our reading):
- 2024-03-06 (pull request, state unknown): "there is an infinite rendering loop that breaks requestRenderMode" Objects reported that they were ready on every frame, and each report asked for a picture. The saving was gone without any error. https://github.com/CesiumGS/cesium/pull/11855
- 2025-03-31 (issue): "Changing the color is still functional, but changing the thickness is not." Years after the mode was added, some kinds of change still did not ask for a picture. Plan a test for each kind of change. https://github.com/CesiumGS/cesium/issues/12543

## google/model-viewer
An HTML element from Google that shows one 3D model in a page. It is a good example for quality that follows the device. License: Apache-2.0.

**Limits of this example:** It is made for one model with few parts, so it does not solve the problem of thousands of objects. Its target is modest. It lowers the resolution only when pictures take longer than 60 ms on average.

**Code and documents:**
- A smooth average decides. The limits for down and up are 60 and 40 ms, so the steps do not change back and forth. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/Renderer.ts#L299-L319
- When the model stops, one last picture is drawn in full resolution, and then nothing. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/Renderer.ts#L321-L331
- The shadow has its own mark and is not drawn again only because the camera moved. https://github.com/google/model-viewer/blob/84aa2eb0c6b7/packages/model-viewer/src/three-components/ModelScene.ts#L1351-L1358

**What the authors wrote** (the part after the quote is our reading):
- 2020-05-28 (pull request, state unknown): "we now detect dropped frames and scale down the rendering appropriately to maintain framerate" The first version measured frames and chose the resolution from them. The same change found that a part without movement was drawn for nothing. https://github.com/google/model-viewer/pull/1227
- 2022-08-30 (pull request, state unknown): "Now we only measure performance while we're rendering." Two years later the measurement had to be repaired. Slow frames from other causes had lowered the sharpness, and it sometimes never came back. https://github.com/google/model-viewer/pull/3752

## pmndrs/react-three-fiber
A layer that describes three.js scenes with React components. It has a demand mode for the drawing loop. License: MIT.

**Limits of this example:** The demand mode must be turned on, and movements must ask for each next picture themselves. The file is from the main branch and may differ in the coming version 10.

**Code and documents:**
- In demand mode a view is drawn only while it has requested frames left. https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415/packages/fiber/src/core/loop.ts#L100-L107
- The loop ends completely when no view needs a picture. https://github.com/pmndrs/react-three-fiber/blob/d23a8b4b6415/packages/fiber/src/core/loop.ts#L115-L123

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-30 (pull request, state unknown): "removing an object from the scene doesn't request a new frame, so it stays on screen until something else invalidates" Adding worked and removing did not. A missed reason looks like a random fault, because any movement of the camera hides it. https://github.com/pmndrs/react-three-fiber/pull/3976
- 2026-09-30 (pull request, state unknown): "four times the pixels the screen can show going 2× → 1×" The pixel ratio can change without a new size, when a window moves to another screen. Listen for it. https://github.com/pmndrs/react-three-fiber/pull/3959

## mrdoob/three.js
The widely used 3D library for the browser. We look at its batch for different shapes and at the switch for shadows. License: MIT.

**Limits of this example:** The library offers the tools but uses none of them by itself. An ordinary scene has one draw call for each object and draws all shadows on each frame. The batch accepts only one material.

**Code and documents:**
- The matrices of all objects lie in one texture. Moving an object changes a few numbers, not the geometry. https://github.com/mrdoob/three.js/blob/66e8c9b1d969/src/objects/BatchedMesh.js#L392-L406
- The program on the graphics chip reads the matrix of its object by number. https://github.com/mrdoob/three.js/blob/66e8c9b1d969/src/renderers/shaders/ShaderChunk/batching_pars_vertex.glsl.js#L10-L22
- With automatic updates off, the shadow pass is skipped until you ask for it. https://github.com/mrdoob/three.js/blob/66e8c9b1d969/src/renderers/webgl/WebGLShadowMap.js#L92-L95

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-18 (pull request, state unknown): "The fps counter drops to like 40fps if I switch to regular meshes." The author compared 8,192 moving objects of different shapes on one computer, 60 pictures a second in a batch against about 40 as single meshes. https://github.com/mrdoob/three.js/pull/25059
- 2023-10-24 (pull request, state unknown): "This PR changes the hidden-visibility matrix to use a 1 in the final field" Hiding an object with a matrix of zeros gave an invalid position. If you write your own table, keep the last number at 1. https://github.com/mrdoob/three.js/pull/27043
- 2026-10-05 (pull request, state unknown): "For large static scenes it doubled the cost of baking the shadow." A shadow that should be drawn once was drawn twice. Count the calls also for the first picture. https://github.com/mrdoob/three.js/pull/34794

## Lessons
- Rest first, then speed. A scene that draws only on change costs nothing most of the time (CesiumJS, React Three Fiber).
- A missed reason for a new picture is the typical fault of this design. Removing, thickness and a new screen were all forgotten once (React Three Fiber, CesiumJS).
- The opposite fault is silent. One part that asks on every frame makes the saving disappear (CesiumJS).
- Use two limits for quality, measure only while drawing, and return to full sharpness at rest (model-viewer).
- Moving objects of different shapes can share one draw call, with their matrices in a texture (three.js).
- Give the shadow its own mark for changes, and check that it is really drawn only once (model-viewer, three.js).

Links checked on 2026-12-27. No person has reviewed this page yet.

Online: https://glak.dev/architectures/show-a-3d-scene-in-a-web-page/
