# Phase 0 · Prepare the case study

Define what the application should do before implementing it.
Related plan: [Study project](full-stack-ai-study-project.md).

## Learning goals

- Break down the shipment tracking problem.
- Define the initial scope.
- Design sample data and a simple user journey.

## Sample shipments

All carriers and tracking identifiers below are fictional. Times are local to Europe/Madrid.

### Shipment A · In transit

```text
Package name: Kitchen table
Fictional carrier: GoParcel
Tracking identifier: RM-00456
Current status: In transit
Last checked at: 2026-12-14 11:25
Estimated delivery date: 2026-12-14 14:00

Tracking events:
- 2026-12-12 09:00 — Package collected
- 2026-12-13 18:30 — Arrived at local depot
- 2026-12-14 08:00 — In transit
- 2026-12-14 11:00 — Out for delivery
```

“In transit” is the broad current status. The latest event, “Out for delivery,” gives more detail: the package is on its final delivery route.

At 11:25, there is no explicit delivery issue to notify the user about. The 14:00 delivery time is an estimate.

### Shipment B · Delivered

```text
Package name: Desk lamp
Fictional carrier: BrightPost
Tracking identifier: BP-00789
Current status: Delivered
Last checked at: 2026-12-14 11:25
Estimated delivery date: 2026-12-14 10:00

Tracking events:
- 2026-12-12 14:00 — Package collected
- 2026-12-13 19:00 — Arrived at local depot
- 2026-12-14 08:00 — Out for delivery
- 2026-12-14 09:40 — Delivered
```

Delivery happened at 09:40, before the 10:00 estimate. The app discovered the delivery when it checked at 11:25. No issue notification is needed.

### Shipment C · Failed delivery attempt

```text
Package name: Mechanical keyboard
Fictional carrier: SwiftParcel
Tracking identifier: SP-000123
Current status: Failed delivery attempt
Last checked at: 2026-12-14 10:15
Estimated delivery date: Unknown

Tracking events:
- 2026-12-12 09:00 — Package collected
- 2026-12-13 18:30 — Arrived at local depot
- 2026-12-14 08:00 — Out for delivery
- 2026-12-14 10:00 — Delivery attempt failed: recipient unavailable
```

The failed delivery attempt at 10:00 triggers a notification when the app discovers it at 10:15:

> Delivery attempt failed for “Mechanical keyboard.” The carrier reported that the recipient was unavailable.

If the app checks again at 10:30 and receives the same event, it updates “Last checked at” without sending another notification about that event.

## Agreed concepts and rules

### Event time and last checked time

- **Event time:** when something happened to the package.
- **Last checked at:** when the app fetched the tracking information.

These can differ. A delivery attempt can happen at 10:00 and be discovered at 10:15.

### Missing estimated delivery date

Show **“Estimated delivery unknown.”** Do not invent a date.

Include an **“Open demo tracking page ↗”** link in the package detail screen. It opens our own mock carrier tracking page in a new tab, clearly labeled **“Demo tracking page — fictional data.”** That page also keeps a missing estimate unknown. Building the page comes later.

### Automatic checks

For the demo, check tracking information automatically every **15 minutes**, even when the user has not opened the app. This interval can be adjusted later. The sample last-checked timestamps above are illustrative snapshots, not a requirement that every shipment shares the same schedule.

- 10:00: a check finds no failed-delivery event yet.
- After that check, the carrier records the failed attempt with an event time of 10:00.
- 10:15: the app discovers the new issue and sends the first notification.
- 10:30: the same event does not trigger another notification.

### Estimated delivery time has passed

For shipment A, suppose the app checks again at 15:00 and the carrier still reports only “Out for delivery.” Show:

> **Out for delivery — estimated delivery time has passed**
>
> Expected today at 14:00. No delivery confirmation yet. Last checked at 15:00.

Keep the carrier's reported status. Passing the estimate alone does not prove that the package is delayed or lost.

The agreed first-version rule is to show this notice in the app and send notifications for explicit issues, such as a failed delivery attempt.

### Repeated checks

A repeated check of the same failed-delivery event must not produce another notification. How to recognize an already-processed event remains an implementation question for a later phase.

## Screen sketches

### Package list

Keep the agreed order: Kitchen table → Desk lamp → Mechanical keyboard.

```text
Parcel Tracking Assistant
My packages                  Issues (1)   [+ Add package]

Kitchen table
In transit · Out for delivery
Estimated delivery: Today at 14:00
Last checked: 11:25                       [View details]
-------------------------------------------------------
Desk lamp
Delivered at 09:40
Last checked: 11:25                       [View details]
-------------------------------------------------------
Mechanical keyboard
Needs attention · Failed delivery attempt
Estimated delivery unknown
Last checked: 10:15                       [View details]
```

### Package detail

Show tracking events **newest first**.

```text
← My packages

Mechanical keyboard
Failed delivery attempt
Carrier: SwiftParcel
Tracking identifier: SP-000123
Estimated delivery: Unknown
Last checked: 14 Dec 2026 at 10:15
[Open demo tracking page ↗]

Needs attention
Recipient unavailable during delivery attempt.

Tracking history · newest first
14 Dec, 10:00 — Delivery attempt failed:
               recipient unavailable
14 Dec, 08:00 — Out for delivery
13 Dec, 18:30 — Arrived at local depot
12 Dec, 09:00 — Package collected
```

### Issue center

```text
← My packages

Issues (1)
Mechanical keyboard
Failed delivery attempt
Reason: Recipient unavailable
Happened: 14 Dec 2026 at 10:00
Detected: 14 Dec 2026 at 10:15
Notification sent: 14 Dec 2026 at 10:15
                                         [View details]
```

“View details” opens the package detail screen. The notification timestamp represents a successful notification in this example. When there are no issues, show **“No packages need your attention.”**

## User journey

**Goal:** understand why the keyboard was not delivered.

1. Receive a notification: “Delivery attempt failed for Mechanical keyboard.”
2. Open the app and see **Issues (1)**.
3. Open the issue center and find **Mechanical keyboard — Failed delivery attempt**.
4. Select **View details**.
5. Read the latest event: **14 Dec, 10:00 — Delivery attempt failed: recipient unavailable**.
6. Understand why the notification was sent and when the attempt happened.

**Outcome:** the user understands the issue without inspecting every package's tracking history. One user journey is enough for Phase 0.

Reuse this journey in later exercises. In Phase 1, use the sample issue to verify that the user can reach the keyboard's details without a mouse. In Phase 4, generate the issue from the simulated tracking check and verify that replaying the event sends no second notification. In Phase 7, automate the path from the simulated failure to the details screen in a browser test. [Full study plan](full-stack-ai-study-project.md)

For the later AI demo, ask “Why wasn't my keyboard delivered, and what can I do next?” The 10:00 event explains that the recipient was unavailable. The next step needs its own source, a relevant passage from a fictional SwiftParcel guide. Use the same question to evaluate the app's agent and the external MCP client. [AI demo and evals](full-stack-ai-study-project.md#agent-and-tool-use)

## Checklist

### Sketch the three screens

Simple boxes on paper or text sketches are enough.

- [x] **Package list:** show our three shipments with status, last checked time, and estimated delivery (actual delivery time for the delivered shipment).
- [x] **Package detail:** show shipment information and the tracking history.
- [x] **Issue center:** show which packages need attention and why.

### Describe the user journey

- [x] Record the steps a user follows to inspect an issue.

Starting example:

> Receive a failed-delivery notification → open the issue center → select “Mechanical keyboard” → read the failed-delivery event.

### Explain and check the behavior

- [x] Explain the difference between an event's time and the last checked time in your own words.
- [x] Review what appears when the estimated delivery date is unknown, including the demo tracking page idea.
- [x] Review which event triggers the first notification for shipment C.
- [x] Confirm that checking the same event again does not send another notification.
- [x] Confirm the rule for an expired delivery estimate: an in-app notice, with issue notifications reserved for explicit issues.
- [x] Agree on automatic checks every 15 minutes for the demo.

## Progress

- [x] Describe shipment A: in transit.
- [x] Describe shipment B: delivered.
- [x] Describe shipment C: failed delivery attempt.
- [x] Record sample behavior and the agreed notification rules.
- [x] Complete the screen sketches.
- [x] Complete the user journey.
- [x] Review the behavior checks together.

**Status: Phase 0 complete.** The rules and examples were reviewed together; explaining all the checks independently in your own words remains a useful practice exercise.

Phase 0 is complete when you can show the sample data and sketches, walk through the user journey, and explain the behavior above. No application code is required for this phase.
