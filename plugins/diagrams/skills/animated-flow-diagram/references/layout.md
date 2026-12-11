# Laying out a flow diagram

Read this before filling in `DIAGRAM.zones`, `nodes` and `edges`. Coordinates are in viewBox units; the page scales them.

## Grid

- Start from a `viewBox` of `[1000, 440]` for up to about 10 nodes. Go taller (`[1000, 560]`) rather than wider: a 16:9 recording needs room for the title and caption.
- Put nodes on rows and columns. Typical sizes: 150 x 56 for a node with a subtitle, 130–150 x 50 inside a zone, 80 x 56 for a person.
- Leave at least 60 units between rows, so arrows and their number badges have room.
- Width check: a bold 14 px label needs about 8 units per character. "Concierge agent" (15 characters) fits in 150.

## Zones

- A zone is a boundary: a network, a platform, a trust zone ("Container Apps environment", "Azure AI Gateway", "Partner tenant").
- Give each zone 15–20 units of padding around its nodes.
- Put the label in a corner that no arrow crosses. Use `anchor: "end"` with `lx` near the right edge for a bottom-right label.

## Ordering nodes to avoid crossings

Two edges between the same two rows cross when their ends are in opposite order. Edges A→X and B→Y, with A left of B on the top row, cross when Y is left of X on the bottom row. So:

- List the edges between each pair of rows, then order each row so that the targets follow their sources left to right.
- When one crossing can't be avoided, route one of the edges around: below the lower row or above the upper row (see routing).
- A node that talks to both rows (for example a backend that the gateway calls) goes at the end of its row, and its long edge goes around the outside.

## Routing edges

- An edge starts and ends on a node's border, not its center: top edge `y`, bottom edge `y + h`, left `x`, right `x + w`. The arrowhead sits at the end, so end exactly on the border.
- **Straight** (`M x1,y1 L x2,y2`) for neighbors.
- **Orthogonal** (`M x1,y1 L x1,ym L x2,ym L x2,y2`) to go around things: drop into the gap between rows, run along it, then turn into the target.
- **Arc** (`M x1,y1 C x1,ytop x2,ytop x2,y2`) to jump over nodes on the same row, from top border to top border.
- Long detours go outside everything else, for example along the bottom of the canvas and up the right side.
- Mark an edge `hidden: true` when it only exists in one scenario: an attack, a refused call, a test call. It stays invisible until a step uses it, so the base picture stays clean.

## Labels and badges

- Each lit edge gets a number badge at its midpoint, so put edge labels off the midpoint: 8–16 units above a horizontal edge, or near one end.
- Label only what the legend can't say: a protocol ("A2A", "gRPC"), a credential ("managed identity", "backend key").
- Keep to 3–6 kinds of traffic. Each kind is a color in the legend; more than six stops being readable.

## Check it

1. Open the page and play every scenario. Look for arrows crossing labels, badges on top of labels, and arrowheads hidden under nodes.
2. Open `?record=1` at the recording size (1280 x 720 or 1080 x 1080) and check that the caption fits on two lines at most.
3. Look at the browser console: the engine logs any step whose edge doesn't exist.
