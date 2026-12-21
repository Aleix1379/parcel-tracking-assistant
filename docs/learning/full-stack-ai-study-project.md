# Study project: an assistant for your shipments

- **Focus** — Full stack development with AI
- **Format** — Practical, individual, progressive project
- **Status** — Learning proposal, open to changes
- **Project** — [Initial shipment tracking idea in the local workspace](../../../../ideas/parcel-tracking-ai-idea.md)

**Where to start.** Phase 0 is complete. Begin with the [first Phase 1 exercise](phase-1-interface.md#first-exercise--render-the-package-list).

## Overview

Build a web application that organizes packages, detects issues, and sends notifications without you having to open it. It will include an assistant for asking questions in natural language and a custom MCP server so you can also check your shipments from an external agent.

The project develops in stages: each one produces something that works, a verifiable exercise, and an explanation of what you learned. The goal is to learn how to build a complete application and justify its design, rather than accumulate technologies.

## Learning objectives

By the end of the main path, you should be able to:

1. Build an accessible, responsive interface with React and TypeScript.
2. Create an API with Python and FastAPI, validate data, and handle errors.
3. Model and query related data with PostgreSQL and SQL.
4. Integrate a tracking data source, accounting for incomplete data and errors.
5. Schedule background checks, recover interrupted work, and avoid sending duplicate notifications for the same event.
6. Build a read-only agent that calls tools for shipment facts, uses retrieval-augmented generation (RAG) for carrier guidance, and is verified with repeatable evaluations (evals).
7. Expose the shipment and guide tools over Model Context Protocol (MCP) so a compatible client can use the same capabilities.
8. Test, document, deploy, and diagnose the application, then explain its design decisions in English.

## The application we want to build

**Demo scenario:** you have three saved packages. One is in transit, another has been delivered, and the third has a failed delivery attempt. The system detects the issue and sends you a notification. When you open the app, you can see what happened and why the notification was generated. You also ask an agent, “Which packages need my attention?”, and it queries your MCP server.

Use the mechanical keyboard's failed delivery throughout development. First show it on the package list. Later, follow the same event through the API, database, and background worker. In the assistant, ask “Why wasn't my keyboard delivered, and what can I do next?” The answer should combine the recorded delivery event with guidance from the fictional carrier's documentation. [Phase 0 user journey](phase-0-case-study.md#user-journey)

**Success criteria:**

- The application works with reproducible mock data and shows when it was updated.
- A query failure is distinguished from a shipment issue.
- The same issue does not trigger a new notification every time the same event is checked.
- The assistant supports shipment facts with tracking events, cites retrieved carrier guidance, and tells the user when either source is missing.
- The same shipment and guide tools work through a compatible MCP client, and a saved evaluation checks retrieval, tool use, and answers.
- The demo explains its limitations and does not require credentials from a real carrier.

Integration with a real provider is a later goal, subject to suitable access, costs, and terms.

## Proposed technologies

| Area | Tool | What you will learn |
| --- | --- | --- |
| Interface | React, TypeScript, HTML, and CSS | Components, forms, state, accessibility, and responsive interfaces. |
| Server | Python and FastAPI | APIs, validation, service integration, and testing. |
| Database | PostgreSQL and SQL | Persistence, relationships, queries, and migrations. |
| AI | A language model and a small set of fictional carrier guides | Agent tool selection, validated inputs and outputs, retrieval with citations, and repeatable evaluation. |
| External agents | Custom MCP server | Exposing controlled queries to a compatible client. |
| Notifications | Scheduler, queue, worker, and test email | Running background checks, recovering pending work, and avoiding duplicate notifications. |
| Delivery | Git, automated tests, Docker, and CI | Reproducibility, change review, and automated checks. |

**Alternative to consider:** Nuxt/Vue, already used on the course website, would let you reuse existing knowledge. React is proposed to practice another ecosystem; you do not need to learn both at once. The AI provider, email service, and deployment environment have yet to be chosen. Real API calls may incur costs; start with limits and mock data.

## Study method

Follow this cycle at each stage:

1. **Study.** Pick one behavior from the phase, write what you expect to see, and review the concepts you need.
2. **Build.** Implement that behavior with mock data. When you get stuck, ask for a hint or an example you can adapt.
3. **Check.** Run the relevant checks as you build. Include a failure case when the feature can fail.
4. **Review.** Give the coding agent one specific task or ask it to review a small change. Read what it suggests, run the relevant checks yourself, and record one suggestion you accepted or rejected and why.
5. **Explain.** Give a short walkthrough in English. Describe what you built, how you verified it, and one trade-off you made. Use the phase's Explain prompt to guide you.

You can spend several sessions on a stage and repeat an exercise if a concept is unclear. The phases are a suggested sequence, with no imposed dates or durations. Use the related courses when a phase calls for them. The [local learning path catalog](../../../../sites/aprender-cloudflare/migrations/0003_ruta_y_primeras_lecciones.sql) describes the topics.

## Phase 0 · Prepare the case study

**Learn:** break down a problem, define scope, and design sample data.

**Practice:** describe the three demo shipments with a name, fictional carrier, identifier, status, query date, and list of tracking events. Sketch the package list, detail view, and issue center.

**Deliverable:** sample data and a simple outline of the user journey.

**Check:** can you distinguish when a tracking event occurred from when you checked the status? What would you show if the estimated date is missing?

## Phase 1 · Build the interface

Follow the [Phase 1 exercise guide](phase-1-interface.md).

**Learn:** components, types, forms, state, accessibility, and responsive design.

**Practice.** Start by rendering the three in-memory shipments in React and TypeScript, in the order shown in the Phase 0 sketch. Then add the detail view with tracking events newest first, the issue center, and a form for adding packages.

**Deliverable:** an interface that can be navigated on mobile and desktop with the three mock shipments.

**Check.** The empty list explains what to do next, and the form flags incomplete data. Find the mechanical keyboard's issue and open its details without a mouse. Use text labels so the difference between “Delivered” and “Needs attention” is clear without color.

**Explain:** which data lives in the interface state, and what happens when you reload the page?

## Phase 2 · Create the API

**Learn:** Python fundamentals, HTTP, routes, contracts, validation, and testing with pytest.

**Practice.** Write an example request and response for adding a shipment. Use it as the contract for the form and API. Build FastAPI endpoints to list, retrieve, and add mock shipments. Connect the interface and show loading, success, and error states.

**Deliverable.** A working flow from the form to the API response, with the example contract and a small set of API tests. Use temporary data for now.

**Check.** Use pytest to test valid creation, invalid input, and a lookup for a shipment that does not exist. Simulate an API outage and check that the interface displays a different message from the missing shipment case.

**Explain:** trace a request from the browser to the server and back. Why must validation also happen on the server?

**Related course:** bringing the assistant to Python and FastAPI.

## Phase 3 · Store the data

**Learn:** SQL, tables, relationships, keys, migrations, and data separation by user.

**Practice.** Model shipments, tracking events, and issues in PostgreSQL. Store the time an event happened separately from the time the app last checked. Decide what identifies a tracking event for a shipment and enforce that uniqueness in the database. Seed the three fictional shipments for one test user and a separate shipment for a second user.

**Deliverable.** A migration and repeatable sample data setup. Shipments and their tracking history remain available after restarting the server.

**Check.** Verify that a shipment's history shows events newest first and that a missing estimate stays unknown. Save the keyboard's failed delivery event twice and verify that the history contains one copy. Before enabling multi-user access, verify that each test user can read their own shipments and cannot read the other's.

**Explain:** why would you separate a shipment from its tracking events? How would you change the schema without losing existing data?

## Phase 4 · Detect issues and send notifications

**Learn.** How a scheduler, a queue, and a worker fit together. Practice persisting events, handling failures, and retrying work.

**Practice.** Simulate the keyboard's failed delivery. Every 15 minutes, have the scheduler put a tracking check on a queue. A separate worker takes the check, fetches events, records the issue, and sends a notification to a test inbox. Start with one worker and keep pending work in durable storage so it can be recovered after a restart. The existing database is one option for the queue.

**Deliverable.** A background check that updates the issue center and sends a test notification while the browser is closed, with a record of what happens when you interrupt or replay the check.

**Check.** Run the same simulated event through these cases.

- The first check detects the issue and generates a notification.
- A second check of the same event does not generate another notification.
- Stop the worker after recording the issue and before sending the notification. Restart it and verify that it picks up the pending work.
- A provider failure is recorded as a query failure, not as a lost package.
- Simulate an email failure before delivery. Verify that the failure is recorded and that a successful retry produces one message in the test inbox.

**Explain.** What does the scheduler do? Where is pending work stored, and what can the worker safely retry? What would you need to know about the email provider if it accepted a message just before the worker stopped?

## Phase 5 · Build and evaluate the shipment agent

**Learn.** How a model chooses tools, uses retrieved text to answer a question, and handles missing information. Practice evaluating tool use, retrieval, and the final answer separately.

### Agent and tool use

Add a conversation where users can ask which packages need attention or why they were notified. Let the model choose from a short list of read-only tools, such as `list_issues` and `get_shipment`. The backend validates tool arguments and enforces shipment ownership. Limit the number of tool calls and handle ambiguity or failure with a clear response.

### RAG for carrier guidance

Write a few short fictional carrier guides, including a SwiftParcel guide for failed deliveries. Give each guide a title and a stable source identifier. Start with keyword search filtered by carrier. Return relevant excerpts and source identifiers through a tool such as `search_carrier_guides`, then give the retrieved excerpts to the model to use in its answer.

For the keyboard question, the shipment tool supplies why the attempt failed. The guide search supplies what the user can do next. Show the tracking event and cite the guide that supports the advice. If the search finds no relevant guide, report that guidance is unavailable.

### Repeatable evals

Save prompts with expected tools, expected source or facts, and pass criteria. Start with these cases and add the expected result from your own test data.

| Case | What to verify |
| --- | --- |
| “Which packages need attention?” | The agent lists issues for the signed-in user and includes the keyboard. |
| “Why wasn't my keyboard delivered, and what can I do next?” | It looks up the shipment, retrieves the SwiftParcel guide, states the recorded reason, and cites the guide for the next step. |
| A similar guide exists for another carrier, with no matching SwiftParcel guide | The retrieval check finds no applicable guide. The answer can explain the event and states that it found no carrier guidance. |
| The estimate is missing or the shipment name is ambiguous | The assistant reports the estimate as unknown or asks which shipment the user meant. Use a separate input for each behavior. |
| A shipment tool fails or a second test user asks for the first user's shipment | The assistant explains the failure or lack of access without revealing protected shipment data. Use a separate input for each behavior. |

Check retrieval against the expected source identifier, tool calls against the task, and the answer against the available evidence. Run the keyboard journey with a real language model and fictional data. Keep the model configuration fixed when running the same evals before and after one prompt or retrieval change. Save actual results, a representative failure, latency, and estimated cost.

**Deliverable.** A working assistant that answers the keyboard question using the shipment tool and carrier guide, plus a rerunnable evaluation with observed results.

**Explain.** What came from the shipment database? What came from the guide? Show one evaluation failure and what you learned from it.

**Related courses:** building an assistant with TypeScript, and evaluating and improving responses. You can first practice the call in TypeScript as the course suggests, then apply what you learned to the Python backend.

## Phase 6 · Expose queries through MCP

**Learn:** tools, contracts, argument validation, access limits, and the differences between an MCP server and the data source.

**Practice.** Create an MCP server with read tools such as `list_shipments`, `get_shipment`, `list_issues`, and `search_carrier_guides`. Reuse the assistant's shipment access rules and guide retrieval. Connect a compatible client locally and ask the same keyboard question through it.

**Deliverable.** A demo where an external agent discovers the MCP tools, looks up the keyboard shipment, and answers with guidance that cites the retrieved source.

**Check.** The client discovers and calls both the shipment and guide tools for the keyboard question. Record the tool calls and source in the Phase 5 evaluation results as a separate MCP case. Check clear errors for invalid arguments and service failures. Confirm that the API, assistant, and MCP apply the same ownership rule when the second test user asks for the first user's shipment.

**Explain:** what role does MCP play, and what remains your application's responsibility? Why should it be unable to query someone else's shipments?

**Related course:** tools, agents, and MCP. Start locally with read access; publishing a remote server and allowing changes are later decisions that require an appropriate access design.

## Phase 7 · Prepare a demo for interviews

**Learn:** documentation, automated tests, containers, continuous integration, observability, and technical communication.

**Practice.** Prepare a README with setup steps, example configuration, architecture, and limitations. Configure continuous integration (CI) to run the build and core checks. Add one automated browser test using the Phase 0 journey. Feed a simulated failed delivery into the app, open the issue center, and verify that the details explain what happened. Deploy a demo using fictional data and verify the journey there.

**Deliverable.** A reproducible demo, a CI result, a short incident write-up, and an English walkthrough for an interview.

**Check.** Another person can run the demo from the README using fictional carrier data. Simulate a provider or email failure, then use a shared job identifier in the scheduler and worker logs to follow the check and explain its outcome. Save the relevant log lines with private data removed.

**Explain in an interview:** what problem it solves, how data travels through the system, why you chose the technologies, how you evaluated the AI, and what you would improve next.

**Related course:** deploying and operating the assistant.

### Interview practice

#### Have you built LLM-powered product features (agents, tool use, MCP, RAG, evals)? Describe one.

Use the failed-delivery assistant as your example after you can demo it. In your English walkthrough, explain the user's question, the tool that supplied the delivery event, how RAG supplied cited carrier guidance, and how an external client used the same tools via MCP. Show an evaluation you ran and explain what you changed or what limitation you found.

Use this answer outline and fill in the result after running your own evals.

> In my parcel tracking project, I built a read-only agent that answers why a shipment failed and what to do next. It calls a shipment tool for the recorded event and retrieves passages from fictional carrier guides for cited advice. I exposed the same tools through MCP and tested them with an external client. I evaluated tool selection, retrieval, and answer accuracy. One result from my evaluation was [observed result], which showed me [change or limitation].

## Optional extensions

- **Real provider:** investigate coverage, availability, access, and costs; retain the simulated mode.
- **Compare retrieval methods.** After the first RAG exercise works, compare keyword and embedding search using the same guide corpus and retrieval evals.
- **Push notifications:** study permissions, device registration, and support for the chosen application type.
- **Actions from the agent:** propose adding a package or marking an issue as reviewed, with permissions and confirmation designed before taking action.
- **Compare models or implementations.** Try another model or a TypeScript implementation and compare results and cost.

You do not need to complete these extensions to have a useful demo. Choose each one based on the problem it solves and what you want to learn.

## Personal progress tracker

| Stage | Status | Evidence or link | What I need to review |
| --- | --- | --- | --- |
| 0. Case study | Complete | [Examples, sketches, and user journey](phase-0-case-study.md) | Practice explaining the behavior checks independently. |
| 1. Interface | Pending | | |
| 2. API | Pending | | |
| 3. Data | Pending | | |
| 4. Issues and notifications | Pending | | |
| 5. Agent, tool use, RAG, and evals | Pending | | |
| 6. MCP | Pending | | |
| 7. Demo | Pending | | |

After each phase, link one piece of evidence in the tracker, such as a screenshot, a test result, or an evaluation report. Record what you found difficult and what you can explain in your own words. Mark the phase complete when you can show its deliverable and demonstrate its checks.

## Starting resources

- [Local course website: catalog and learning path](../../../../sites/aprender-cloudflare/README.md).
- [React: getting started](https://react.dev/learn) and [React with TypeScript](https://react.dev/learn/typescript).
- [FastAPI: first steps](https://fastapi.tiangolo.com/tutorial/first-steps/).
- [PostgreSQL: SQL tutorial](https://www.postgresql.org/docs/current/tutorial-sql.html).
- [Model Context Protocol: introduction](https://modelcontextprotocol.io/docs/getting-started/intro).

## Next exercise

Start Phase 1 by building the package list in the React frontend. Use the [three sample shipments](phase-0-case-study.md#sample-shipments) as in-memory data.

1. Define a TypeScript type for the fields the list shows.
2. Render Kitchen table, Desk lamp, and Mechanical keyboard in that order. Show each status and last checked time, the table's estimate, the lamp's delivery time, and the keyboard's unknown estimate.
3. Check that the keyboard's failed delivery is clear from the text and that the list is readable on a narrow screen. Explain which values came from the sample data and which the component chose how to display.

The detail view, issue center, and add form come after the first list renders correctly.
