---
name: occam-code-skill
description: Implement a new research project or extend an existing study with paper experiments, following the minimal project conventions used in steer. Use this skill to turn a research question into runnable code, measured results, and figures.
---

# Occam Code Skill

Start with one research question. In the user's chosen workspace, use the existing environment to take the shortest path from the input, through the method, to a result that answers the question. Create directories as files need them.

Keep these instructions and all future updates to the skill in English.

## Code and project structure

- Put experiment-specific sampling, parameters, execution, and analysis in `experiments/<experiment>/`. One entry point is enough for a simple experiment. Split measurement, analysis, and plotting into separate files when they need to run independently.
- Keep the main method in `core/<method>/` so the main and supplementary experiments call the same implementation. Keep measurements that explain an individual observation in the relevant experiment. For a new baseline, ablation, or appendix experiment, reuse existing inputs and methods and specify only the conditions that change.
- Maintain one active research approach. Before switching approaches, archive the previous implementation and its results outside the active workflow and verify that both can be recovered. Preserve data outside version control separately. Keep entry points, configuration, and documentation focused on the current approach. Leave switches for earlier approaches, compatibility entry points, and the history of the transition out of the active workflow.
- Put project input data in `data/` when the project has such inputs. Use `configs/` only when there are multiple model or evaluation configurations. Run experiments from the project root with a module entry point such as `python -m experiments.<experiment>` or by running a standalone experiment script directly.
- Create or update a README at any directory level only when the user explicitly requests it.

## Extending and checking the layout

Use the bundled [layout script](scripts/layout.py) with Python 3.7+ in the selected workspace. Run it when a concrete file or result needs a directory. Repeating an extension reuses the same directory. For SSH work, run the script on the remote Python interpreter. You can stream it over standard input to avoid copying it into the project.

```sh
python3 /path/to/layout.py --root . extend experiment ablation
python3 /path/to/layout.py --root . extend features ablation --condition baseline
python3 /path/to/layout.py --root . audit
```

In a workspace opened with Forceps, automatically apply this skill to research and experiment tasks, including follow-ups. Use `layout` on its pinned server and workspace to run this helper remotely. For figures in this task, use the same session and its `plot` command with the project interpreter.

Use `method NAME` for shared code, `experiment NAME` for an experiment, `output NAME` for results, and `features NAME` for reusable arrays. The two output areas accept an optional model or condition. Use `data` and `configs` only as needed.

After changing the layout or generating new artifacts, run `audit` in the project root. It lists candidate paths and reasons, including caches, editor backups, OS metadata, and additional image formats alongside a same-stem PDF in `outputs/`. Review the findings against the task before proposing cleanup. Names alone cannot establish whether research code or data is unused. The audit is read-only and prints its findings to the terminal. Exit codes are 0 for no candidates, 1 for candidates, and 2 for an error.

## Results and reuse

- Write results to `outputs/<experiment>/`. Add subdirectories only for models or conditions that the experiment actually compares. Retain the records behind each summary, along with the sample details, conditions, and evaluation criteria needed to interpret them.
- Prefer CSV for tables. Use JSON or JSONL for other structured records, including JSONL for per-sample records. When useful, store large features, tensors, or raw arrays in a separate directory such as `outputs/<experiment>/features/`, in a format native to the data. Have downstream analyses read them by path so they can reuse the data with different analysis parameters.
- In a Forceps workspace or when the user explicitly invokes `$occam-code-skill`, apply `$cube-plot-style` to every new or revised figure in that task. Read the installed plotting skill at `../cube-plot-style/SKILL.md` on the Mac and consult its style guide before plotting. Outside Forceps, if this research skill was selected automatically, follow the plotting skill's explicit-invocation policy. The [Cube Plot Style repository](https://github.com/BlkMagicX/cube-plot-skill) contains the published guide.
- Export new and revised figures as PDF only by default. If the user explicitly requests other formats, export exactly the requested set. Redraw from saved data for presentation changes. When samples, methods, or scoring inputs change, recompute only the affected results.
- Do not write or run smoke tests. Do not add SHA-256, other hashes, checksums, or fingerprint inventories to experiments, archiving, or reuse. When a calculation needs verification, compare a specific value or output with a known expectation.
- Write or generate an experiment report only with the user's explicit permission. Save data and artifacts during normal runs. Distinguish new measurements, reused results, and illustrative data. Never present a target value from a paper as a measured result.
