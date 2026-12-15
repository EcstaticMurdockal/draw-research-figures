<p align="center">
  <img src="docs/cover.svg" alt="Draw Research Figures — Editable diagrams for papers and talks" width="100%">
</p>

<p align="center">
  <a href="https://github.com/EcstaticMurdockal/draw-research-figures/archive/refs/heads/main.zip"><img src="docs/download.svg" alt="Download ZIP" height="36"></a>
  <a href="#try-a-prompt"><img src="docs/prompt.svg" alt="Try a prompt" height="36"></a>
  <a href="#build-locally"><img src="docs/build.svg" alt="Build locally" height="36"></a>
  <a href="references/style.md"><img src="docs/guide.svg" alt="Style guide" height="36"></a>
</p>

**Draw Research Figures** turns research notes into an illustrated paper figure and a separate 16:9 slide. Follow a sample through the model, inspect the equations beside each operation, and compare measured results in the same diagram. The labels, formulas, drawings and arrows stay editable in **PowerPoint** and **draw.io**.

You review the scientific logic first. Then you see both layouts before export. [How technical details are checked](references/density.md)

## Dengue prediction

*Forecasting · Six experiments in Brazil* · [Figure specification](examples/dengue-prediction/dengue-prediction.json) · [Example prompt](#try-a-prompt)

Which model would you choose if large misses mattered most? The shared GRU had the lowest RMSE across all four history windows. The adaptive ensemble had the lowest MAE. The two plots show how close they came.

![One-month-ahead dengue forecasting across Brazil. A rolling timeline separates fitting, validation and scoring. The shared GRU uses each municipality’s own scale. The 50-municipality diagnostics and nationwide internal validation have separate results.](examples/dengue-prediction/dengue-prediction-paper.png)

<details>
<summary><strong>See the slide</strong> · Compare the two error metrics alongside the model</summary>

![The 16:9 version keeps the local and shared objectives, climate inputs and GRU readout on the left. The right column shows the ensemble weights, MAE and RMSE for four lookbacks.](examples/dengue-prediction/dengue-prediction-talk.png)

</details>

| Layout | Editable files | Exports |
| --- | --- | --- |
| Paper | [PowerPoint](examples/dengue-prediction/dengue-prediction-paper.pptx?raw=1) · [draw.io](examples/dengue-prediction/dengue-prediction-paper.drawio?raw=1) | [PDF](examples/dengue-prediction/dengue-prediction-paper.pdf) · [PNG](examples/dengue-prediction/dengue-prediction-paper.png) |
| Slide | [PowerPoint](examples/dengue-prediction/dengue-prediction-talk.pptx?raw=1) · [draw.io](examples/dengue-prediction/dengue-prediction-talk.drawio?raw=1) | [PDF](examples/dengue-prediction/dengue-prediction-talk.pdf) · [PNG](examples/dengue-prediction/dengue-prediction-talk.png) |

**How to read the evidence**

Experiments 1–5 used a fixed sample of 50 municipalities. The 23.0–24.5% reduction in pooled MAE compares shared and local GRUs in that sample. Experiment 6 compared four history-only approaches in all 5,570 municipalities. It reused the 2019–2023 targets, so future-period validation remains open.

The plots show two of the four national approaches. Each point averages three run-level scores from Table 6B. The filled circles mark the shared GRU and the open diamonds mark the adaptive ensemble. The tables give the exact means. The plots omit variation across runs.

## Access Is Not Use

*Mechanism · Health economics* · [Figure specification](examples/access-is-not-use/access-is-not-use.json) · [Example prompt](#explain-the-hearing-aid-mechanism)

A clinic has one hour of follow-up time. Two patients already receive 30 minutes each. When a third patient arrives, who gives up time? The paper diagram connects that booking decision to the subsidy, the benefits patients expect and their decision to buy a hearing aid.

![The subsidy affects adoption. At a fully booked clinic, a larger weighted caseload lowers the support each unit of demand receives. A feedback arrow links expected benefit to purchase. A curve, three ways of dividing an hour and the marginal loss formula explain the consequences.](examples/access-is-not-use/access-is-not-use-paper.png)

<details>
<summary><strong>See the slide</strong> · Follow a patient to the clinic and compare the appointments</summary>

![A patient asks about a follow-up appointment. Spare slots allow existing visits to continue. At full capacity, h = K/D. The appointment book shows B, A and a new patient sharing sixty minutes.](examples/access-is-not-use/access-is-not-use-talk.png)

</details>

| Layout | Editable files | Exports |
| --- | --- | --- |
| Paper | [PowerPoint](examples/access-is-not-use/access-is-not-use-paper.pptx?raw=1) · [draw.io](examples/access-is-not-use/access-is-not-use-paper.drawio?raw=1) | [PDF](examples/access-is-not-use/access-is-not-use-paper.pdf) · [PNG](examples/access-is-not-use/access-is-not-use-paper.png) |
| Slide | [PowerPoint](examples/access-is-not-use/access-is-not-use-talk.pptx?raw=1) · [draw.io](examples/access-is-not-use/access-is-not-use-talk.drawio?raw=1) | [PDF](examples/access-is-not-use/access-is-not-use-talk.pdf) · [PNG](examples/access-is-not-use/access-is-not-use-talk.png) |

**Follow the green dashed arrow.** Buyers anticipate the benefit of follow-up care when deciding whether to purchase. When the clinic is full, an increase in weighted caseload reduces the time available per unit of load at fixed capacity. The model holds booking weights fixed within each rule.

**Compare the two booking rules.** With equal shares, both current patients give up 10 minutes. If B keeps 30 minutes, A gives up 15. The curve and the 60-minute example illustrate the model. The slide lets you track A’s visit from 30 minutes to 20 under equal sharing, or to 15 if B keeps the original appointment.

**Handwritten equations.** [CuteNote](https://github.com/EmteeWhy/CuteNote) sets the upright equations and headings. The renderer uses the bundled [regular](assets/fonts/CuteNote/CuteNote-Regular.ttf) and [bold](assets/fonts/CuteNote/CuteNote-Bold.ttf) faces under the [SIL Open Font License](assets/fonts/CuteNote/OFL.txt). Install both faces locally to match the PDF when editing in draw.io.

## Picture recall

*Experimental design · Fictional example* · [Figure specification](assets/example.json)

Both groups study eight word–picture pairs. One group spends four seconds guessing and two seconds seeing each pair. The other sees the pair for all six seconds. Everyone takes the same test 24 hours later.

![The two study routines converge on a test 24 hours later. Each reader names the pictures from word cues and receives a score from zero to eight.](examples/picture-recall/picture-recall-paper.png)

<details>
<summary><strong>See the slide</strong> · The shared test moves below the two groups</summary>

![The two study conditions sit side by side above a common 24-hour recall test, with the same timing and score range as the paper figure.](examples/picture-recall/picture-recall-talk.png)

</details>

| Layout | Editable files | Exports |
| --- | --- | --- |
| Paper | [PowerPoint](examples/picture-recall/picture-recall-paper.pptx?raw=1) · [draw.io](examples/picture-recall/picture-recall-paper.drawio?raw=1) | [PDF](examples/picture-recall/picture-recall-paper.pdf) · [PNG](examples/picture-recall/picture-recall-paper.png) |
| Slide | [PowerPoint](examples/picture-recall/picture-recall-talk.pptx?raw=1) · [draw.io](examples/picture-recall/picture-recall-talk.drawio?raw=1) | [PDF](examples/picture-recall/picture-recall-talk.pdf) · [PNG](examples/picture-recall/picture-recall-talk.png) |

## State feedback

*Model architecture · Fictional example* · [Figure specification](assets/model.json)

The encoder packs the input into a state. The readout inspects it. The dashed teal arrow takes the state back to the encoder only when another time step exists.

![Input passes through the encoder to the state and then to the readout. A dashed return arrow leads from state to encoder only if a next time step exists.](examples/state-feedback/state-feedback-paper.png)

<details>
<summary><strong>See the slide</strong> · The return path wraps around its condition</summary>

![The encoder sits above the state. The readout is on the left, with the conditional feedback loop on the right.](examples/state-feedback/state-feedback-talk.png)

</details>

| Layout | Editable files | Exports |
| --- | --- | --- |
| Paper | [PowerPoint](examples/state-feedback/state-feedback-paper.pptx?raw=1) · [draw.io](examples/state-feedback/state-feedback-paper.drawio?raw=1) | [PDF](examples/state-feedback/state-feedback-paper.pdf) · [PNG](examples/state-feedback/state-feedback-paper.png) |
| Slide | [PowerPoint](examples/state-feedback/state-feedback-talk.pptx?raw=1) · [draw.io](examples/state-feedback/state-feedback-talk.drawio?raw=1) | [PDF](examples/state-feedback/state-feedback-talk.pdf) · [PNG](examples/state-feedback/state-feedback-talk.png) |

## Try a prompt

Download and unzip the repository. Open the folder in an AI coding agent that can read files and run Python. Ask it to follow [SKILL.md](SKILL.md) and attach your research notes. If you’ve already installed the skill, invoke `$draw-research-figures` directly.

### Recreate the forecasting figure

Try this with the [included data and equations](examples/dengue-prediction/dengue-prediction.json). The example reproduces the figures from reported results. Training the forecasting models would require separate data and code.

```text
Use $draw-research-figures with the Dengue prediction example.
Keep the data, rolling split, model internals and all six experiments
in one diagram. Show where the city-specific scales enter the forecast
and how the climate branch differs from the history-only model.

Keep the 50-municipality comparison separate from national validation.
Plot G0 and the adaptive ensemble from the two supplied matrices.
Let readers check the four lookbacks against the exact means.

First show me the equations and evidence behind the arrows.
After I approve them, preview both the paper and the 16:9 layout.
```

### Explain the hearing-aid mechanism

Here’s a short prompt for the [hearing-aid example](#access-is-not-use).

```text
Use $draw-research-figures to illustrate this model for a paper and a talk.

A subsidy lowers the price of a hearing aid and may bring in new users.
New and existing users share a clinic’s follow-up appointments.

Compare a clinic with spare appointments to one that is fully booked.
In the second case, hold capacity K fixed. As weighted caseload D rises,
support per unit of load falls (h = K/D). Existing users may get less care.

Use the hearing-aid example's specification for the equations.
On the paper figure, connect expected benefit back to purchase.
Include the adequacy curve, the marginal loss to existing users and
three ways to split 60 minutes among B, A and a new patient.
Keep the positive intercept and label the curve as illustrative.

For one 16:9 slide, follow a patient to the clinic. Show the price,
purchase condition, weighted caseload and three appointment rows.
Use upright CuteNote for formulas. Show how A’s minutes change.
Keep h = K/D on the fully booked branch. Label both views as a model
mechanism. Show me the logic first, then let me review both layouts.
```

**Check the logic first.** An arrow straight from “more hearing aids” to “less care” would hide the assumption that new visits compete for scarce appointments.

**Review both layouts next.** Trace expected benefit back to purchase on the paper figure. Check that each allocation sums to 60 minutes and that the slide puts the equation beside the full calendar.

## Build locally

To reproduce the figures in the gallery, run the following commands from the repository root. These commands use a Bash shell and Python 3.10 or newer. Make sure `fc-match` (Fontconfig) and `soffice` (LibreOffice) are on your path. Install **Nunito** and **Caveat** in regular and bold, plus **Liberation Serif** to match the earlier examples. The PowerPoint files embed the handwriting and label fonts. See the [font licenses](docs/font-licenses.txt).

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install "python-pptx>=1,<2" Pillow PyMuPDF fonttools

python3 -B scripts/figure.py examples/dengue-prediction/dengue-prediction.json out/dengue --final
python3 -B scripts/figure.py examples/access-is-not-use/access-is-not-use.json out/aftercare --final
python3 -B scripts/figure.py assets/example.json out/recall --final
python3 -B scripts/figure.py assets/model.json out/feedback --final
```

For your own figure, copy a specification and run `--check` to test the graph and geometry. Use `--proof` for layout previews. After review, `--final` writes an editable PowerPoint, a draw.io diagram, a vector PDF, and a high-resolution PNG for each layout.

The builder checks formula indices, table dimensions, plot ranges, labels and arrow endpoints across the editable files. When you change a matrix, rebuild the figure to update the plot. Check the scientific interpretation against your source and verify connector bends after moving a group.

[Research checks](references/logic.md) · [Drawing guide](references/style.md) · [File format and build options](references/build.md) · [Example files](examples/)
