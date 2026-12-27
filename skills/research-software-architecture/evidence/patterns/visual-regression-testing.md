# Visual Regression Testing

Compare new pictures of the interface with approved ones, so that an unplanned change of its look is seen before release, and a person decides if it was intended.

Also called: Screenshot Testing, Picture Comparison Tests, Visual Diff Testing, Golden Image Tests

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): Covers the look of shared components, which unit and integration tests cannot see. A person approves each new picture.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Compares one chosen frame, drawn with a fixed seed and time, and also the still version.
- [Show a 3D scene in a web page and keep it light](../show-a-3d-scene-in-a-web-page.md): Compares pictures before and after each optimization, with a fixed time and camera.

## In a real project: element-hq/element-web
Element, a chat application for the Matrix network that runs in the browser.

- What it does: Playwright compares pictures that are stored in the repository. All pictures are taken in one Linux container, and changing parts such as times are masked.
- Limits: The pictures are compared only in Chrome. Firefox and Safari run the same tests without the comparison. The repository holds many picture files, and unstable pictures still need repairs.
- The reason for the container. A person must not update pictures directly on their own computer. https://github.com/element-hq/element-web/blob/4825122f0b83/docs/playwright.md#L385-L393
- Each picture test must carry a tag. The team can then run or update only these tests. https://github.com/element-hq/element-web/blob/4825122f0b83/packages/playwright-common/src/expect/screenshot.ts#L55-L84
- The pipeline finds stored pictures that no test uses any more. https://github.com/element-hq/element-web/blob/4825122f0b83/packages/playwright-common/src/stale-screenshot-reporter.ts#L9-L13
- 2023-03-21 (issue): "These all seem to fail because the (keyboard?) focus varies between test runs." Five picture tests failed without a change in the product. Where the focus is belongs to the fixed state too. https://github.com/element-hq/element-web/issues/24881
- 2023-11-24 (commit): "Use Playwright snapshot utility instead of Percy" The team moved from a hosted service to pictures in its own repository. The message does not give the reason. https://github.com/element-hq/element-web/commit/a231a8d543a3

## In a real project: elastic/kibana
Kibana, the web interface for searching and showing data in Elasticsearch. Here a team removed its picture tests with the hosted service Percy.

- What it does: Delete them. They had stopped running on normal changes, and the teams confirmed that they did not need them.
- Limits: Kibana did not give up pictures completely. The current code still has its own comparison of pictures for functional tests. The links show the state just before the removal.
- A switch turned the pictures off, and the test continued with only a warning in the log. https://github.com/elastic/kibana/blob/a0df48362b64/test/visual_regression/services/visual_testing/visual_testing.ts#L63-L71
- A separate set with its own configuration. It was easy to leave out of the normal run. https://github.com/elastic/kibana/blob/a0df48362b64/test/visual_regression/config.ts#L15-L29
- 2022-08-22 (pull request, merged): "That workflow was not possible; therefore, the Percy project was largely abandoned." The plan was that developers see and repair a difference in their own pull request. Without that step, the tests lost their use. https://github.com/elastic/kibana/pull/139252
- 2022-07-14 (pull request, merged): "I'm not sure how to verify these tests and can't find any documentation." The first removal was taken back on the same day. A colleague from quality assurance wrote that the tests still ran before releases and that nobody had asked. The final removal came two months later. Name an owner, and ask who uses the tests before you delete them. https://github.com/elastic/kibana/pull/136437

## Problem
A small change in shared styles can move a button on a page that nobody opened. Normal tests stay green, because the button is still there and can be clicked. People who check by eye look at a few pages, get tired and forget how it looked before.

## How it works
Take a picture of a component or page in a fixed state and store it as the approved picture, called the baseline. On each change take the picture again under the same conditions and compare the pixels. If they differ, the test shows old, new and difference. A person either repairs the code or approves the new picture together with the change. The hard part is to get the same picture twice. Fix the browser, system, fonts, size, data, time, random values and animation. This is not a functional test, because a perfect picture can have a dead button.

## Fits when
- Many screens share styles or components, and one change can affect all of them
- The look is the product, such as a design system, charts, maps, a drawing tool or an editor
- You are about to change CSS, a theme or a component library and want proof that nothing else moved

## Leave it out when
- The design changes every week. Each change then only produces pictures to approve
- Nobody has time to look at differences. A test that is always approved protects nothing
- The question is about behaviour, text or a calculation. Check that value directly
- Your component library or its hosted service already tests the components. Test only how you combine and theme them

## Costs
- Unstable pictures cost time, and after some false alarms people stop looking
- Baselines must be updated, stored and reviewed. Many large pictures also make a repository heavy
- The approved picture can itself contain a fault

## Often used together in the pages
[End-to-End Testing](end-to-end-testing.md), [Metrics Collection](metrics-collection.md), [Code Splitting](code-splitting.md), [Image Optimization](image-optimization.md), [Pause When Out of View](pause-when-out-of-view.md), [Reduced Motion and a Pause Button](reduced-motion.md)
