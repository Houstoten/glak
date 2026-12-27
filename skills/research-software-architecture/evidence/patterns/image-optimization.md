# Image Optimization

Send each visitor an image in about the size it is shown, in a well-compressed format and at the right moment, so that pages load quickly without visible loss.

Also called: Responsive Images, srcset, Thumbnails, Image Resizing, Lazy Loading Images, WebP and AVIF

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Delivers the still version as a small picture. It is the first thing shown and the thing shown when nothing may move.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Gives images a fitting size and reserved space, and loads only the lower ones later.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Delivers a still picture of the scene. It is shown first and stays if 3D is not available.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Makes smaller versions in a background job after the upload has finished.

## In a real project: discourse/discourse
Discourse, forum software where users upload many images.

- What it does: For a large image in a post, Discourse makes a smaller copy and sharper copies for screens with more pixels. The page lists them in srcset, and the original opens after a click.
- Limits: It lists copies by pixel density (1.5x, 2x) and not by width. This fits posts of one known width, but a layout with changing image widths needs widths and sizes.
- The copy is used only if its file is really smaller than the original. Then srcset is filled. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/cooked_processor_mixin.rb#L535-L570
- A lock lets each web server resize only one image at a time, because resizing can use all of its processor time. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/optimized_image.rb#L13-L26
- 2025-01-21 (pull request, merged): "Lazy-loading is most beneficial on large one-off images which are often rendered outside the viewport." Lazy loading was removed from small profile pictures, because it made them appear later. It is not a setting for every image. https://github.com/discourse/discourse/pull/30897

## Problem
An editor uploads a 6 MB photo from a phone, and the page shows it 400 pixels wide. Every visitor downloads all 6 MB. Images lower on the page compete with the main one. Images without a known size push the text down when they arrive.

## How it works
Keep the original, and make several smaller versions of it, at upload or on first request. In the page, list the versions with srcset and tell the browser with sizes how wide the image will be shown. The browser chooses. Encode photos as WebP or AVIF and keep JPEG or PNG for clients that need it. Give width and height so that space is reserved. Load images below the first screen with loading="lazy". Load the main image at once, and mark it with fetchpriority="high". Give each version its own address, so browsers and a content delivery network can keep it for a long time.

## Fits when
- Users or editors upload images, and pages show them in several sizes
- Images are a large part of what the page downloads

## Leave it out when
- A few fixed images; resize and compress them once by hand or in the build, and add width, height and loading="lazy" where it fits
- Icons and simple drawings; use SVG
- People need the exact original, as in medical or print work. Offer it as a download next to a preview

## Costs
- Resizing uses much processor time and memory, and a bad file can stop a worker
- Old versions must be made again when sizes or quality settings change, and deleted with the original

## Often used together in the pages
[Code Splitting](code-splitting.md), [Lazy Activation](lazy-activation.md), [Finite State Machine](finite-state-machine.md), [Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Pause When Out of View](pause-when-out-of-view.md)
