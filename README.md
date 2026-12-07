# PM Workflow Automation Agent

A Python agent that prepares a weekly product brief from sprint tickets and customer feedback. The example follows a fictional team building a campus app for comparing academic minors. An advisor review is blocking a release, and a usability session explains why the prerequisite information matters.

[Read the example brief](examples/weekly-brief.md) · [Inspect the agent](agent.py) · [See the evaluation tests](test_agent.py)

## Run the demo

From the repository root, run the following with Python 3.10 or newer. The offline demo uses the standard library, needs no account, and selects records in input order.

```sh
python agent.py
python -m unittest -v
```

## Run with an LLM

Set the environment variable `OPENAI_API_KEY` in your terminal, then run the command below. Live mode sends the selected sprint snapshot to OpenAI and uses your API quota. The default model is `gpt-4.1-mini`. Use `--model` to select another Chat Completions model that supports function calling and JSON output.

```sh
python agent.py --live --input examples/sprint.json
```

The agent can call two read-only tools. `read_tickets` returns ticket IDs, statuses, owners, and descriptions. `read_feedback` returns observations and their source IDs. The model chooses the call order, selects the items to highlight, and orders them within each section. A Python renderer uses the selected IDs to copy the underlying facts into the brief. This keeps the owner's name, ticket status, and customer observation traceable to the input.

## How output is evaluated

Before printing, the agent checks that it read both sources, included every blocker, placed each ticket under the correct status, and used valid, unique IDs. Each other nonempty category gets one or two items. A failed report goes back to the model with a specific correction. The run stops after six model turns.

The tests exercise the tool exchange with a simulated model, correction after an invalid response, unknown IDs, omitted blockers, incorrect status, duplicate IDs, and empty inputs. These checks measure factual grounding and coverage. Reviewing whether the *most important* feedback was selected still takes product judgment. To try this yourself, add a third feedback record, rank the three before running live mode, and compare your top two with the agent's picks.

## Customize

Copy `examples/sprint.json` and replace the sample tickets and feedback. Keep IDs unique and use `done`, `blocked`, or `in_progress` for ticket status. Pass the new path with `--input`. To save a Markdown report, redirect standard output:

```sh
python agent.py --input examples/sprint.json > weekly-brief.md
```

The included example report was produced by the offline baseline. The project includes no measured productivity gains or live-model accuracy benchmark.
