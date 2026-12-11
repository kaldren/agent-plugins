---
name: animated-flow-diagram
description: Builds an animated, interactive architecture flow diagram as one self-contained HTML page - boxes for components inside zones (networks, platforms, gateways), arrows colored by kind of traffic, and scenarios that play step by step with moving dashed arrows, numbered badges, refused calls in red and a step list that explains each hop. Also exports the animation to MP4 and GIF for LinkedIn, slides or a README. Use when the user asks for an animated or moving architecture diagram, a diagram with arrows that move or light up, "show how a request flows through the system", "explain the flow step by step", a request path or sequence walkthrough on an architecture picture, a diagram like the A2A lab console's, or a GIF, MP4 or video of an architecture flow to share. Not for static diagrams (Mermaid or a plain picture is enough there).
---

# Animated flow diagram

One HTML file, no dependencies: an SVG architecture diagram where each **scenario** lights up its path one **step** at a time. People pick a scenario and watch the calls move; the same page records to MP4 and GIF, frame by frame.

## 1. Gather the content

Get these from the project (code, IaC, README) or the conversation. Ask only for what you can't infer.

- **Nodes:** the components, each with a name and a short subtitle that says what matters about it ("internal ingress", "needs backend key", "gpt-5-mini").
- **Zones:** the boundaries that explain the design: a network, a platform, a gateway, a tenant.
- **Kinds of traffic:** 3–6, each a color in the legend (for example model call, MCP tool call, A2A, user request, backend call).
- **Scenarios:** 2–6 stories, each a list of steps. A step is one hop on one edge, with one sentence that says what happens there and why. Mark a step `deny: true` when the call is refused; it turns red. A scenario of refused calls (401, 403, 429) is often the most convincing one.

Write step text for someone who doesn't know the system: say who calls whom, with what credential, and what the gateway or server checks. One sentence each.

## 2. Build the page

1. Copy [templates/flow-diagram.html](templates/flow-diagram.html) to where the user wants it (for example `docs/flow.html`).
2. Replace only the `DIAGRAM` object at the top of the script. Its example content (agents behind an AI gateway) shows every feature: zones, kinds, hidden edges, labels, refused steps. Change `TIMING` only if steps need more reading time.
3. Lay the nodes and edges out with [references/layout.md](references/layout.md): rows and columns, node order that avoids crossings, edges that start and end on node borders, `hidden: true` for edges that only one scenario uses.
4. Edge ids are `<from>-<to>` and node ids contain no dashes: the engine uses the id to highlight both nodes.

Don't change the engine below the `DIAGRAM` object unless the user asks for different behavior. If the diagram goes into an existing app (as in the A2A lab console), keep the engine and feed it scenarios from the app; the steps can come from an API.

## 3. Check it

Open the page in a browser (or headless with Playwright) and take screenshots:

- Each scenario: `flow.html?scenario=<id>`. Check that arrows don't cross labels, badges don't cover text, and arrowheads end on borders.
- Record mode at the target size: `flow.html?record=1`. Check that the caption fits.
- The browser console: the engine logs steps that name a missing edge.

Fix the layout and look again. Two or three rounds is normal.

## 4. Share it

- **Interactive:** the HTML file itself. It works opened from disk or hosted anywhere static. If you can publish a web page for the user (for example as a claude.ai artifact), offer that link.
- **Video and GIF:** run the recorder. It needs `uv` and `ffmpeg`, and installs Chromium for Playwright the first time.

  ```bash
  uv run scripts/record.py docs/flow.html --out docs/flow                       # 1280x720 MP4 + GIF, all scenarios
  uv run scripts/record.py docs/flow.html --out docs/flow-square --size square --scenarios order,denied
  ```

  Options: `--size landscape|square|portrait|WxH`, `--scenarios` (ids, in order), `--theme light|dark`, `--fps`, `--gif-fps`, `--gif-width`, `--formats mp4,gif`.

Tell the user, without being asked:

- **A GIF or video can't be interactive.** It loops the animation, but nobody can click a scenario. To keep it interactive, share the MP4 or GIF for the feed, and put the link to the HTML page in the post or the first comment.
- **For LinkedIn, the MP4 is usually best:** it plays natively in the feed and stays sharp. A square (1080 x 1080) or portrait (1080 x 1350) video takes more room in the mobile feed than a landscape one. Use the GIF where only an image fits, such as a README, Slack or slides, and keep it under about 10 MB (lower `--gif-width` or `--gif-fps`, or record fewer scenarios).
- One to three scenarios make a better post than all of them: each scenario adds about 5–15 seconds.
