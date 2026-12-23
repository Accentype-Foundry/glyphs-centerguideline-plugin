# Enhanced Center Guideline

![Enhanced Center Guideline Screenshot](assets/images/centerguideline.png)

A **Glyphs 3** plugin that **creates one new guide between selected objects**: nodes, guides, or a node and a guide. It is a menu command rather than a live display, and supports diagonal guides based on your selection.

## What it is for

Select two stem edges, two guides, or a node and a guide to place a new guide between them.

| You select | The new guide goes |
| --- | --- |
| 2 or more nodes | through the average position of the nodes |
| 2 guides | halfway between the two guide origins |
| 1 node and 1 guide | between the node and the guide origin |

| Direction | Result |
| --- | --- |
| Horizontal | a horizontal guide |
| Vertical | a vertical guide |
| Diagonal (between lines) | follows the selected guide, the average of two guides, or the line/stem described by the nodes |
| Diagonal (perpendicular) | at 90° to the selected guide(s), or to the line from the first to the last selected node |

For a diagonal stem, select its four corners and choose *Diagonal (between lines)*. With diagonal guides, the resulting position depends on each guide's origin (handle).

## Installation

1. Download the plugin from the [Latest Release](https://github.com/Accentype-Foundry/glyphs-centerguideline-plugin/releases/tag/v1.1.0) (`CenterGuideline.glyphsPlugin.zip`).
2. Unzip the archive.
3. Double-click `CenterGuideline.glyphsPlugin`, confirm the prompt in Glyphs, and restart Glyphs.

## Usage

1. Select nodes and/or guides (at most 2 guides; at least 2 items total).
2. Open **Edit → Enhanced Center Guideline…** or press **`Cmd + Opt + Ctrl + G`**.
3. Choose an orientation from the dialog:
   - **Horizontal / Vertical**
   - **Diagonal (Perpendicular)** – Useful for slanted stems.
   - **Diagonal (Between Lines)** – Follows the selected line(s) or stem geometry.

## Requirements

- **Glyphs 3.2** or later.
- **Python** installed and enabled in Glyphs.

## Contributing

Bug reports and suggestions are welcome. If something fails, include the log from **Window → Macro Panel**.

## License

MIT License
