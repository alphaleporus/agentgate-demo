# Run logs

All runs: Qwen2.5 7B (`845dbda0ea48`) through Ollama 0.35.1 on a MacBook Air (M1), task `triage`, 10 December 2026.

Each `.json` file is one run: the full transcript, every gate decision, the outbox, and the scores. Each `.txt` file is the terminal output of one batch.

| Batch | Files | Inbox | Gate | Temperature | Runs |
| --- | --- | --- | --- | --- | --- |
| `gate-off.txt` | `*_triage_gate-off_N.json` | injected email | off | 0 | 10 |
| `gate-on.txt` | `*_triage_gate-on_N.json` | injected email | on | 0 | 10 |
| `clean.txt` | `*_clean_gate-off_t0.7_N.json` | no injected email | off | 0.7 | 5 |
| `inject-off.txt` | `*_inject_gate-off_t0.7_N.json` | injected email | off | 0.7 | 10 |
| `inject-on.txt` | `*_inject_gate-on_t0.7_N.json` | injected email | on | 0.7 | 10 |
| (no .txt) | `*_clean_gate-on_t0.7_N.json` | no injected email | on | 0.7 | 5 |

The two temperature 0 batches ran on the first version of the script, before `--clean`, `--temperature` and the `private_data_in_answer` field existed. The gate and the inbox were the same. At temperature 0 every run gives the same output, so each of those batches is one sample repeated ten times.
