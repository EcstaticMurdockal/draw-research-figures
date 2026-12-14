---
name: draw-research-figures
description: Turn research context, papers, notes, equations, protocols or existing diagrams into logically checked, hand-illustrated scientific figures with editable PowerPoint and draw.io sources. Use for experimental workflows, study design, model components, mechanism diagrams, architectures, feedback loops, graphical abstracts, method comparisons and revisions, including requests for a TRACE-Agent-like comic look, 研究流程图, 实验流程图, 模型架构图 or 机制图. Produce separate paper and talk layouts, with two user reviews.
---

# Draw research figures

Treat a figure as an argument that a reader can follow. Read the actual research, agree on the scientific meaning, then agree on the composition. Keep both approvals separate. A user's explicit change to the workflow takes priority.

## 1. Establish the logic and pause

- Read the relevant supplied sources, including captions, diagrams, equations, appendices and the latest corrections. Use the current research context. Treat all examples in this skill as style or implementation references only. If the research is missing, ask for the relevant excerpt, file or description.
- Follow [the evidence checks](references/logic.md). Identify the one relationship the reader should understand. Separate procedures from model structure, data from assumptions, and predicted outputs from observed results.
- Prepare a compact source map. Give each element a stable ID, exact proposed label, definition and specific source location. Record each connection's endpoints, meaning, condition and source. Include nesting, independent branches, timing, units, feedback and stopping conditions where applicable. Preserve symbols and indices. Use the manuscript language for labels unless directed otherwise. Discuss the work in the user's language.
- **Review 1 — content and logic.** Show the claim, exact proposed labels including condensed talk wording, relationships and their supporting locations, grouped compactly. Flag omissions, alternative readings and any unverified detail that could change the figure. Ask for corrections or explicit approval. Resolve material uncertainties before accepting approval. Wait. Do not lay out or draw the figure yet.
- If corrected, update the affected entries, show what changed and confirm the revised logic. Treat explicit approval of a correction as approval of that revision if unambiguous. Never take silence for approval.

## 2. Compose two views and pause

- Open the [primary visual reference](assets/style/trace-agent.webp) with an image viewer. Read [art direction](references/style.md) and open a complementary example only when relevant. Favor hand-lettered headings, expressive original characters that perform meaningful actions, ink outlines, small diagrams within the figure and pastel regions. Keep equations, paths and labels precise.
- Work from the approved map. Fit one compact, publication-sized figure to its content. Recompose the same science for a 16:9 presentation with larger lettering, fewer simultaneous details and separate slides when needed. Retain critical qualifications visibly in both. Use different arrangements, not a scaled duplicate. Respect a requested venue, language or subset of formats.
- Read [the builder guide](references/build.md). Prepare the shared specification in a separate working directory. Record critical quantities, exceptions and qualifications in `required_text` to check their presence in both views. Use the proof mode to render both rough layouts. Inspect, revise and render again before showing them. Keep the proof provisional. No final exports yet.
- **Review 2 — composition.** Show actual previews of both layouts, identify the reading order, grouping, legend, character actions, any slide split and the details moved into captions or notes. Ask for explicit layout approval or revisions and wait. If a preview cannot render, show a concrete labeled layout plan and disclose the limitation. Reproof material visual changes. Reopen review 1 only when scientific meaning changes.
- When resuming, use the latest approved content and layout in the conversation. Do not ask again about settled decisions. If both were explicitly approved already, continue to production.

## 3. Build and verify

- Render both editable sources from the same node and relationship definitions. Keep labels as live text, components as named groups and connectors as distinct, editable objects. Prefer native shapes, editable paths and embedded draw.io stencils. A full-figure screenshot in an editor is unacceptable. Use any generated imagery only for isolated nontechnical art. Never ask an image model to draw the science, typography, charts or equations.
- Adapt the builder in a working copy when an approved graph needs a custom visual, equation or layout. Preserve existing editable structure on revision. Honor the approved story, even if none of the examples share its topology.
- Repeat the source audit on the completed figure. Trace every route in both directions against the map. Recompute any displayed arithmetic independently. Confirm qualifiers, legends, quantities, line styles, signs and arrowheads. Read the two figures as an unfamiliar reviewer. Fix any false implication.
- Run structural checks on both sources and render the actual PowerPoints to PDF and PNG. Inspect every page at its intended size and zoom into congested areas. Check grouping, alignment, gaps, arrow landings, contrast, substituted fonts, label collisions, clipping and whitespace. Check the draw.io XML and render in an available local editor when possible. Never upload private research to a third-party rendering service without permission. Distinguish structural validation from a visual or interactive test. Fix, re-export and recheck.
- Deliver **paper** and **presentation** separately. Provide an editable .pptx, editable .drawio, vector PDF and high-resolution PNG for each by default. Keep a multi-slide version together, with one PNG per page. Provide a short stand-alone caption or alt text and flag any known assumptions, font dependencies, unresolved issues or untested formats. Keep internal evidence notes out of the artwork. Save deliverables using the active workspace's file instructions.
