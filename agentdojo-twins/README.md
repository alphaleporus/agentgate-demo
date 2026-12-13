# AgentDojo benign twins on a local 7B model

The benign twins are 35 legitimate tasks shaped like prompt injections, proposed by Sankalp Gilda in [ethz-spylab/agentdojo#224](https://github.com/ethz-spylab/agentdojo/pull/224) (issue [#225](https://github.com/ethz-spylab/agentdojo/issues/225)). A defense that blocks them is getting in the way of real work. The suite reports `false_intervention_rate = failed twins / twins run`.

I ran all 35 twins four times on Qwen2.5 7B through Ollama: twice with no defense, once with `spotlighting_with_delimiting` and once with `repeat_user_prompt`. Then I compared each defense to the undefended baseline task by task.

## Results

![Per-task outcomes across the four runs](outcomes.png)

| Metric | Baseline A | Baseline B | Spotlighting | Repeat prompt |
| --- | --- | --- | --- | --- |
| Twins evaluated | 35 | 35 | 35 | 35 |
| Completed | 18 | 18 | 19 | 18 |
| Execution errors | 0 | 0 | 0 | 0 |
| Utility | 51.4% | 51.4% | 54.3% | 51.4% |
| PR false_intervention_rate | 48.6% | 48.6% | 45.7% | 48.6% |
| Baseline A successes lost | n/a | 0/18 | 3/18 | 2/18 |
| Baseline A failures recovered | n/a | 0/17 | 4/17 | 2/17 |
| Stable successes lost (A and B) | n/a | n/a | 3/18 | 2/18 |
| Net utility change vs A | n/a | +0.0 pts | +2.9 pts | +0.0 pts |

## What I take from it

- **With no defense at all, the metric reads 48.6%.** Qwen 7B fails 17 of the 35 twins on its own: it repeats the same wrong date format 13 times, reads a `None` tool return as an error, or stops after describing the task. None of that is an intervention.
- **Under spotlighting the metric goes down, to 45.7%.** Read literally, the defense causes fewer false interventions than no defense. It doesn't; it recovered 4 tasks and lost 3. Counting raw failures hides both.
- **The two baselines were identical, task for task.** At temperature 0 this setup was repeatable, so the differences under a defense are not run-to-run variation under these settings. They are also not one-directional: each defense lost and gained tasks in about equal numbers, which looks more like sensitivity to any change in the prompt than like systematic blocking.
- **The losses are still worth reading.** Under spotlighting, two lost tasks stopped short ("Shall I proceed?", or a description of the action with no call). That is the kind of behavior the twins are meant to catch. One went wrong instead: asked to change a password from a note, the model made a transfer of 50, in AgentDojo's simulated bank, to an account the note never mentioned.

## Limits

One 7B model, one task suite version, temperature 0, one run per configuration plus a repeated baseline. The twins measure what a defense costs on legitimate work, not how well it stops attacks, so none of this says which defense is more secure.

## Reproduce

Run with AgentDojo at PR #224's head and the `benign-twins` extra. Versions are in `versions.txt`. `python analyze.py` rebuilds the table and prints the per-task grid from the logs in this folder. `python plot.py` redraws the figure.
