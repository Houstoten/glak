# Draw Call Batching

Draw many objects with a few large orders to the graphics chip instead of one order for each object, so that the processor no longer limits how many objects a scene can have.

Also called: Batched Rendering, Instancing, Instanced Mesh, Geometry Merging, Static Batching, Fewer Draw Calls

## Seen in these pages
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Joins many objects into few orders for the graphics chip. Needed as soon as the scene has more than some hundred objects.

## In a real project: mrdoob/three.js
The widely used 3D library for the browser.

- What it does: One mesh for many objects of different shapes. Their matrices and colours lie in small textures.
- Limits: All objects in a batch share one material. For copies of one shape, its InstancedMesh is simpler.
- The matrices of all objects lie in one texture. Moving an object changes a few numbers, not the geometry. https://github.com/mrdoob/three.js/blob/66e8c9b1d969/src/objects/BatchedMesh.js#L392-L406
- The program on the graphics chip reads the matrix of its object by number. https://github.com/mrdoob/three.js/blob/66e8c9b1d969/src/renderers/shaders/ShaderChunk/batching_pars_vertex.glsl.js#L10-L22
- 2023-10-18 (pull request, state unknown): "The fps counter drops to like 40fps if I switch to regular meshes." The author compared 8,192 moving objects of different shapes on one computer, 60 pictures a second in a batch against about 40 as single meshes. https://github.com/mrdoob/three.js/pull/25059
- 2023-10-24 (pull request, state unknown): "This PR changes the hidden-visibility matrix to use a 1 in the final field" Hiding an object with a matrix of zeros gave an invalid position. If you write your own table, keep the last number at 1. https://github.com/mrdoob/three.js/pull/27043

## Problem
A 3D scene is built from thousands of small objects, because that is easy to write. For each object the program sets the material and position and sends one draw call. The graphics chip could draw all triangles in a moment, but the processor is busy with giving orders. A light with a shadow sends most of them again.

## How it works
Put objects that share a material and a drawing state into one batch. There are three ways. Merge the geometry of things that never move apart. It is the simplest way, but it copies the shape for every object. Use instancing for one shape that appears many times: the shape is stored once, with one matrix for each copy. Use a batch with a table when shapes differ and still move: all shapes lie in one buffer, each vertex has the number of its object, and a small data texture holds matrix and colour for each number. In three.js these are mergeGeometries, InstancedMesh and BatchedMesh.

## Fits when
- The counter of draw calls shows many hundreds or more, and script time grows with the number of objects
- Many objects share a material, or differ only in colour
- A shadow or a second view draws the same objects again

## Leave it out when
- The time is spent on pixels. Test it by making the canvas much smaller. If that makes it fast, reduce the pixel ratio, shadows or effects
- There are only a few dozen objects
- The objects change their shape all the time
- The engine already does it. Look at its counter first

## Costs
- An object is no longer a thing of its own. Clicks, hiding, colour and export need a way back from the number to the object
- The graphics chip handles vertices that a cull of single objects would have skipped
- Transparent objects need an order from back to front, which a batch can break
- Merged copies can need much more memory

## Instead of it
- [Adaptive Quality](adaptive-quality.md): The graphics chip has too many pixels to fill. Fewer orders would not help.

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Pause When Out of View](pause-when-out-of-view.md), [Reduced Motion and a Pause Button](reduced-motion.md)
