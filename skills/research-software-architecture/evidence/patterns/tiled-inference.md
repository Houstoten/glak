# Tiled Inference

Run a model on overlapping pieces of an input that is too large for memory, and join the results so that no border between the pieces is visible.

Also called: Overlap-Tile Strategy, Sliding-Window Inference, Sliced Inference, Tiled Upscaling

## In a real project: Comfy-Org/ComfyUI
A program for image and video models, in which users connect steps into a graph.

- What it does: Enlarging starts with tiles of 512 pixels and an overlap of 32. When memory runs out, the tile is halved, down to 128. The borders fade into each other.
- Limits: The overlap is the same for every model in this step, although some models look further than others. It throws no edge away, so guesses at the border are mixed in with a small weight.
- Only a lack of memory leads to smaller tiles. Every other error ends the step at once. https://github.com/Comfy-Org/ComfyUI/blob/f9d2c1082613/comfy_extras/nodes_upscale_model.py#L84-L101
- The weights fall towards the border of each tile, and the width of the fading grows with the enlargement. https://github.com/Comfy-Org/ComfyUI/blob/f9d2c1082613/comfy/utils.py#L1263-L1273
- 2023-07-24 (commit): "Use bigger tiles when upscaling with model and fallback on OOM." OOM means out of memory. Small tiles for everybody were replaced by large ones with a way back. https://github.com/Comfy-Org/ComfyUI/commit/a51f33ee4920
- 2026-03-08 (pull request, merged): "there are rare paths that can OOM on allocations made outside the pytorch allocators" A lack of memory can appear as another kind of error. If the program does not know it, the way back to smaller tiles never starts. https://github.com/Comfy-Org/ComfyUI/pull/12835

## In a real project: Project-MONAI/MONAI
MONAI, a library for medical images. Its models mark organs or tumours in scans with three dimensions, which are often too large for one run.

- What it does: One general function moves a window over the scan, runs the model on several windows at once, and joins the results by weight. The owner chooses size, overlap and kind of weight.
- Limits: All windows count the same unless the caller asks for a softer weight. When memory runs out, the user must choose a smaller window. The joined result must fit into memory as a whole, and work on this was still open when we checked.
- The two ways to join. Equal weights are the default, and the second trusts the middle of each window more. https://github.com/Project-MONAI/MONAI/blob/b4dce70e165d/monai/inferers/utils.py#L96-L101
- The windows can run on the GPU while the joined result stays in normal memory. https://github.com/Project-MONAI/MONAI/blob/b4dce70e165d/monai/inferers/utils.py#L114-L117
- The sum is divided by the sum of the weights, so places with more overlap do not become brighter. https://github.com/Project-MONAI/MONAI/blob/b4dce70e165d/monai/inferers/utils.py#L334
- 2025-11-30 (pull request, merged): "implicit guessing (heuristics) for channel-last data has been avoided" Data in another order of dimensions can be cut along the wrong side. The function does not guess the order. It now stops if the number of dimensions is wrong, but a wrong order with the right number still passes. https://github.com/Project-MONAI/MONAI/pull/8645

## Problem
The memory that an image model needs grows with the number of pixels. A model that handles a small picture fails with "out of memory" on a large photo, scan or satellite image. Making the picture smaller first destroys the detail that was wanted.

## How it works
Cut the input into tiles that fit into memory and that overlap. Run the model on one tile at a time, or on a few. Throw away the outer edge of each result, where the model lacked its surroundings. In the rest of the overlap, let one tile fade out while the next fades in, and divide by the sum of the weights, so that brightness stays right. Keep the joined result in normal memory. When a tile does not fit, make tiles smaller down to a limit. The needed overlap follows from how far the model looks around each pixel.

## Fits when
- The model works on local detail: enlarging, removing noise, marking areas, finding small objects
- The input is larger than the memory allows, or larger than the pictures the model was trained on

## Leave it out when
- The whole picture fits. One run is faster and has no joins
- The answer depends on the whole picture, such as its subject or mood. Use a smaller version of it
- A generative model would invent each tile alone. Use a method made for this, or accept changes only where a wrong detail does no harm
- Your library has it already, for example enable_tiling for the image decoder in Diffusers, SAHI for object detection or sliding_window_inference in MONAI. Set its options

## Costs
- It is slower than one run, because overlaps are calculated twice or more
- Tiles can differ in colour, brightness or invented detail
- Tile size, overlap and edge become settings that must be tested for each model
