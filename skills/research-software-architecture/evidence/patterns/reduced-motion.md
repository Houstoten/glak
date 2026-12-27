# Reduced Motion and a Pause Button

Give people control over movement: start still if their device asks for less motion, and show everybody a button that pauses movement which starts by itself.

Also called: prefers-reduced-motion, Pause, Stop, Hide, Motion Preference, Accessible Animation

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Shows the still version to people who asked for less movement, and gives everybody a visible button for movement that starts by itself.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Shows a still scene, or cuts instead of camera flights, to people who asked for less movement.

## In a real project: twbs/bootstrap
Bootstrap, a widely used library of styles and components for web pages. The example is the carousel, a row of slides, in the code for version 6.

- What it does: Both parts. Slides do not move by themselves unless the site owner asks for it, and a play and pause button is part of the component. With less motion requested, a slide changes at once and does not glide.
- Limits: The site owner must add the button to the HTML. In the code that we read, the device setting removes the gliding but does not stop the automatic change of slides, so the button is needed there too.
- A click on pause, or any other use of the carousel, ends the automatic movement until the person starts it again. https://github.com/twbs/bootstrap/blob/1ad03a13b2e7/js/src/carousel.ts#L841-L857
- The device setting is a separate check that replaces the gliding with an instant change. https://github.com/twbs/bootstrap/blob/1ad03a13b2e7/js/src/carousel.ts#L483-L484
- The documentation advises against automatic slides, and says why a pause on hover does not meet WCAG 2.2.2. https://github.com/twbs/bootstrap/blob/1ad03a13b2e7/site/src/content/docs/components/carousel.mdx#L340-L342
- 2021-01-06 (issue, comment): "once a carousel starts and can't be paused/stopped (other than leaving your mouse over it, or keyboard focus on it) it essentially violates" The old component stopped only under the mouse or focus. The sentence ends with a link to rule 2.2.2. https://github.com/twbs/bootstrap/issues/32649#issuecomment-755014281
- 2026-06-08 (pull request, merged): "This makes autoplay intentional and accessible" The repair came more than five years later, because changing the default would have broken existing sites. Decide this at the start. https://github.com/twbs/bootstrap/pull/42484

## In a real project: WordPress/gutenberg
Gutenberg, the block editor of WordPress. The example is the video that can play behind the text of a Cover block.

- What it does: Only the first part so far. If the visitor's device asks for less motion, the background video does not play by itself.
- Limits: Other visitors still have no pause button for this video, and the authors say so. The setting is read once, so a change needs a new page load. An uploaded video is saved with autoplay and is stopped by the script.
- The script stops a video that the HTML has started. This is weaker than starting still. https://github.com/WordPress/gutenberg/blob/06bf01edba7e/packages/block-library/src/cover/view.ts#L23-L36
- One shared function reads the setting. It does not follow later changes. https://github.com/WordPress/gutenberg/blob/06bf01edba7e/packages/block-library/src/utils/reduced-motion.ts#L1-L16
- 2026-10-13 (issue, comment): "it doesn't satisfy WCAG 2.2.2, which wants a way to pause or stop anything that plays for more than five seconds regardless of preference" The person who built the support for reduced motion says that it is only half of the work. The request for a button was still open when we checked. https://github.com/WordPress/gutenberg/issues/38975#issuecomment-6138435501
- 2026-10-14 (issue, comment): "each one has its own API for sending a pause signal to its player" A reason why the button is harder. Videos from other sites need their own connection, so plan for them early. https://github.com/WordPress/gutenberg/issues/38975#issuecomment-6167000457

## Problem
Moving backgrounds, sliding panels and videos that start alone make some people dizzy or sick, and others cannot read the text beside them. Many systems have a setting for less motion, but a page must react to it. The setting alone is also not enough.

## How it works
Use two controls together. First, write the still version as the normal style, and add movement only when the media query prefers-reduced-motion does not say reduce. Second, show a pause button for all movement that starts by itself, lasts more than five seconds and stands beside other content. For such movement WCAG, the W3C accessibility guidelines, requires a mechanism to pause, stop or hide it, unless the movement is essential. This is rule 2.2.2 at level A, the lowest level. A button is the clearest way. The device setting only decides how the page starts. The button decides after that.

## Fits when
- Something moves, scrolls or blinks by itself, such as a background video, carousel, ticker or animated picture
- Interaction causes large movement, such as parallax, zoom, page transitions or smooth scrolling
- Content changes by itself, such as a live list. Rule 2.2.2 covers this too, and there the first five seconds are not free

## Leave it out when
- The page has no movement of its own. Do not add a setting for nothing
- The movement is essential, for example the preview in an animation tool. WCAG makes an exception, but keep a pause button if you can
- A native video player with visible controls already has the pause button. Then only the automatic start needs the check
- Your component library handles both parts. Turn its option on and test it, because some libraries ignore the setting by default

## Costs
- Every animation needs a still version that makes sense, and somebody must design it
- Videos, canvas drawings, embedded players and libraries each need their own connection to the control
- Both states must be tested, or one of them breaks without anybody noticing

## Often used together in the pages
[Metrics Collection](metrics-collection.md), [Visual Regression Testing](visual-regression-testing.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Pause When Out of View](pause-when-out-of-view.md), [Lazy Activation](lazy-activation.md)
