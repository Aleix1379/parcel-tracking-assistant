# Phase 1 · Build the shipment tracking interface

Build a React and TypeScript interface that lets someone browse three packages, inspect their tracking history, find a delivery issue, and add a package. Use the [Phase 0 case study](phase-0-case-study.md) as your source for the data and screen sketches. This phase runs in the browser with in-memory data. [Full study roadmap](full-stack-ai-study-project.md#phase-1--build-the-interface)

## First exercise · Render the package list

From the repository root, run `pnpm run dev:frontend` and open the URL Vite prints. Start in [`TrackingPage.tsx`](../../apps/frontend/src/features/tracking/TrackingPage.tsx), where the starter screen displays “The frontend is ready.” Use the [setup instructions](../../README.md#development) if you need to revisit the development commands.

1. Define a TypeScript type for what a package row needs. Include a stable ID, package name, status, last checked time, and the delivery times that can be absent. Use the [three Phase 0 shipments](phase-0-case-study.md#sample-shipments) as fixtures.
2. Render the fixtures in order. Use the stable ID as the React key and move repeated row markup into a component if it helps you see what each row receives as props.
3. Check the rendered facts against the table below. Make the list readable at a narrow viewport before moving to the detail view.

| Package | Status text | Delivery information | Last checked |
| --- | --- | --- | --- |
| Kitchen table | In transit · Out for delivery | Estimated delivery at 14:00 | 11:25 |
| Desk lamp | Delivered | Delivered at 09:40 | 11:25 |
| Mechanical keyboard | Needs attention · Failed delivery attempt | Estimated delivery unknown | 10:15 |

These are the fixed Phase 0 times for 14 December 2026 in Europe/Madrid. If you display relative dates such as “Today,” make sure the label is accurate on the day you run the demo.

Before moving on, explain which values came from the fixtures and which labels or formatting decisions were made by the component. [React learning guide](https://react.dev/learn) · [React with TypeScript](https://react.dev/learn/typescript)

## Exercise 2 · Open a package and read its history

Add a **View details** control for each package and a way back to **My packages**. On the detail view, show the selected package's carrier, tracking identifier, status, delivery information, last checked time, and its tracking events newest first. Give repeated **View details** controls accessible names that identify the package.

Store the selected shipment ID if you use React state for navigation. Look up the current shipment from that ID so the list and details read from the same data. Sort a copy of the events if you sort them for display.

Open the mechanical keyboard. The first event should show that the recipient was unavailable at **10:00**. The last checked time should still read **10:15**, and the estimate should remain unknown.

## Exercise 3 · Find the failed delivery in the issue center

Add **Issues (1)** to the package list and open an issue center that shows the mechanical keyboard's failed attempt, the reason, when it happened, and when it was detected. Use the existing shipment and sample event to derive the issue count and its details. The notification time in the [Phase 0 sketch](phase-0-case-study.md#issue-center) is a fictional example you can display as demo data.

Make the issue's **View details** control open the same package detail view. Try the issue center with a fixture containing only the table and lamp. The count should be zero and the view should say “No packages need your attention.”

## Exercise 4 · Add a package in memory

Add an **Add package** form. For this exercise, use package name, carrier, and tracking identifier as the required fields. Label each field and show a message near it for missing or whitespace-only input. Confirm that an invalid submission leaves the package list unchanged.

On a valid submission, add one package to the list and show its entered values where relevant. Give it a stable ID and show that tracking information is pending. Its tracking history starts empty, its estimate is unknown, and it has no last checked time yet. Reload the page and observe the list return to the three fixtures.

Try the list with an empty fixture. The empty state should explain how to start and give the user access to **Add package**.

## Verify the phase

- [ ] On narrow and wide screens, the list, detail, issue center, and form are readable and usable. Check that long identifiers fit and that the page has no unintended horizontal scrolling.
- [ ] With the keyboard only, start at **My packages**, open **Issues (1)**, open the mechanical keyboard's details, and return to the list. Check that focus stays visible and reaches a useful place after each view change.
- [ ] With status colors removed or ignored, the labels still distinguish **In transit**, **Delivered**, and **Needs attention**.
- [ ] The keyboard's history shows the 10:00 failure first, last checked shows 10:15, and the estimated delivery remains unknown.
- [ ] The empty list and empty issue center show their expected messages. A missing form field produces a visible error, and valid input adds one package that disappears on reload.

Use the existing test setup in [`App.test.tsx`](../../apps/frontend/src/App.test.tsx) to practice checking observable behavior. After the list works, check the three package names in display order. Once the other views are ready, check the issue-to-detail path and an invalid form submission. Use the browser for the keyboard and layout checks.

Run the repository's existing checks from the root after implementing the phase.

```sh
pnpm test
pnpm run lint
pnpm run format:check
pnpm run build
```

## Explain and record what you learned

Give a short walkthrough in English. Open the keyboard issue and explain the two timestamps. Then add a package and reload. Explain which values live in React state, which are derived from the shipment data, and why the added package disappears.

Ask for feedback on one exercise at a time. Record one suggestion you accepted or rejected and why. When you can demonstrate the interface and its checks, link a screenshot or test result in the [progress tracker](full-stack-ai-study-project.md#personal-progress-tracker). Then use the form's fields to start the [Phase 2 API contract](full-stack-ai-study-project.md#phase-2--create-the-api).
