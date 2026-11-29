
# Llama-3.1-8B-Instruct__project-oracle_10: Customer-Message Triage

**Built with Llama**

A fine-tuned Llama 3.1 8B Instruct that reads a customer message for an online shop in Malaysia (English, Malay or mixed) and returns a structured triage record. Fine-tuned with QLoRA in Unsloth Studio and published as a Q4_K_M GGUF. See [why we chose QLoRA](#method-and-justification).

**Model:** [HannHamidi/HannHamidi/Llama-3.1-8B-Instruct__project-oracle_10-GGUF on Hugging Face](https://huggingface.co/HannHamidi/Llama-3.1-8B-Instruct__project-oracle_10-GGUF) ·(Q4_K_M GGUF, `Modelfile`, system prompt, licence files)

## Contents
- [Overview](#overview)
- [Results](#results)
- [Quick start](#quick-start)
- [Dataset](#dataset)
- [Training](#training)
- [Evaluation](#evaluation)
- [Repository structure](#repository-structure)
- [Limitations](#limitations)
- [License](#license)

## Overview
Shop support teams receive many messages in English, Malay and a mix of both. This model reads one message and returns the category of the problem, how urgent it is, and whether a person needs to handle it, so routine messages can be sorted automatically and urgent ones reach a human quickly. It was fine-tuned to return only the JSON record, in the right format, with labels that follow the course's triage rules.

**Input**
```
  Third time writing about my missing parcel. Nobody has replied to me.                                                                                                                   
```

**Output**
```json
"role": "assistant", "content": "{\"category\": \"delivery\", \"urgency\": \"medium\", \"needs_human\": true}"
{"category": "delivery", "urgency": "medium", "needs_human": false}
```

| Field | Values |
|---|---|
| `category` | delivery, refund_return, product_fault, payment_billing, account_access, general_enquiry |
| `urgency` | low, medium, high |
| `needs_human` | true, false |

## Results
Snapshot from 26 Nov 2026: rank 3 of 10, leaderboard model number 1795679437. The pass mark was 75% and this model passed.

| Measure | Result |
|---|---|
| Overall score | 76% |
| Change from the untuned base model | +45 points (untuned base about 31%) |
| Category | 93% |
| Urgency | 92% |
| needs_human recall | 85% |
| JSON only | 100% |
| Hard cases | 79% |

The untuned figure is the overall score minus the leaderboard's change value (76% − 45 = 31%). The leaderboard does not show the untuned model's per-field results.

15 standard and 15 hard cases, temperature 0, system prompt from [`data/system_prompt.txt`](data/system_prompt.txt).

### Our own 30 held-out test cases
| Model | All three correct | Category | Urgency | needs_human recall | JSON only |
|---|---|---|---|---|---|
| **This model** | 90% | 90% | 100% | 100% | 100% |

| Subset | Cases | All three correct |
|---|---|---|
| Standard | 15 | 93% |
| Hard (Malay, two issues, tone, an order inside the message) | 15 | 87% |

The model scored higher on our own 30 cases (90%) than on the lecturer's benchmark (76%). With only 30 cases, treat the lower, leaderboard figure as the more cautious estimate. We did not run the untuned model on our own 30 cases; the commands to do so are in [Evaluation](#evaluation).

The full tuned-model report is in [`results/report_tuned.md`](results/report_tuned.md), with the raw answers in [`results/predictions.jsonl`](results/predictions.jsonl).


## Quick start
Use the system prompt in [`data/system_prompt.txt`](data/system_prompt.txt) and temperature 0.


### Option 1: Ollama, straight from Hugging Face
```bash
ollama run hf.co/HannHamidi/Llama-3.1-8B-Instruct__project-oracle_10:Q4_K_M
```
Paste the prompt from `data/system_prompt.txt` as the system message, then send a customer message.

### Option 2: Ollama with the included Modelfile (system prompt and temperature 0 already set)
```bash
pip install -U huggingface_hub
hf download eliiii1/Llama-3.1-8B-Instruct__project-oracle_10 --local-dir triage-model
cd triage-model
ollama create triage -f Modelfile
ollama run triage "The courier cancelled my delivery slot without telling me."
```
`serving/Modelfile` in this repository is the same file. The GGUF itself is not stored on GitHub; download it from Hugging Face as above.

We tested the fine-tuned model in Unsloth Studio with the system prompt at temperature 0, on English and Malay messages, and it returned only valid JSON. The published Q4_K_M GGUF file itself was not separately tested.

### Requirements
| Option | Hardware | Tested version |
|---|---|---|
| Ollama | CPU or GPU, about 8 GB RAM or VRAM free for the 4.9 GB Q4_K_M file | Not recorded |


## Dataset

| Split | File | Examples | Source | Languages |
|---|---|---|---|---|
| Train | [`data/train_split_clean8.jsonl`](data/train_split_clean8.jsonl) | 514 | Class data plus AI-assisted examples | English, Malay, mixed |
| Validation | [`data/val_split_clean8.jsonl`](data/val_split_clean8.jsonl) | 81 | Same | Same |
| Test | 30 held-out cases (`E001` to `E030`), never used for training | 30 | Course test cases | English, Malay, mixed |


**Label distribution (training set)**
| Category | Count |
|---|---|
| delivery | 106 |
| payment_billing | 96 |
| product_fault | 84 |
| refund_return | 79 |
| general_enquiry | 76 |
| account_access | 73 |

| urgency: low | medium | high | needs_human: true | false |
|---|---|---|---|---|
| 129 | 247 | 138 | 220 | 294 |

**Format** (one JSON object per line):
```json
{"conversations": [
  {"role": "system", "content": "<short triage instruction>"},
  {"role": "user", "content": "<customer message>"},
  {"role": "assistant", "content": "{\"category\": \"delivery\", \"urgency\": \"low\", \"needs_human\": false}"}
]}
```

- **Collection and labelling:** We used the course's class data (`train_raw.jsonl` and `data_starter.xlsx`). We added more examples written with AI help, in English, Malay and mixed language, and followed the course labelling rules. We did not check the AI-written labels by hand. The files have no id column, so our rows cannot be told apart from the class rows.
- **Cleaning:** We removed duplicates and wrong labels, and made sure the train, validation and test data do not overlap. [`scripts/make_splits.py`](scripts/make_splits.py) splits the class data and checks for duplicates and test leaks. The final `*_clean8.jsonl` files also contain our added examples, so running `make_splits.py` alone will not recreate them.
- **System prompts:** Training uses a short prompt ([`data/system_prompt_training.txt`](data/system_prompt_training.txt)). Testing and serving use a longer prompt ([`data/system_prompt.txt`](data/system_prompt.txt)) with extra urgency and escalation rules. Note: `make_splits.py` writes `system_prompt.txt` into every training row.
- **Data licence:** The class data is course material and stays under the course's permissions. The rows we added are released under CC BY 4.0 (free to reuse with credit).

## Training
### Method and justification
**Chosen method:** QLoRA, a form of supervised fine-tuning where the base model is loaded in 4-bit and a small LoRA adapter is trained on top.

| Option considered | Advantages | Disadvantages | Chosen? |
|---|---|---|---|
| Full fine-tuning | Every weight can be adjusted | Demands much more GPU memory and training time for an 8B model, and 514 examples could easily be overfitted | No |
| LoRA (16-bit base) | Light adapter, quick to train | Keeps the base model at higher precision, so it takes more memory than the 4-bit setup | No |
| QLoRA (4-bit base + LoRA) | Light adapter, low memory use, finishes in minutes on a single GPU | Training in 4-bit may cost a little quality | **Yes** |

These options were compared on paper only. QLoRA is the only one we actually trained.

**Why this method:** Our task is narrow: the model only has to produce one fixed JSON format. The dataset is also small, at 514 examples. For that situation, a LoRA adapter on top of the 8B model is enough to learn both the output format and the labels. Loading the base model in 4-bit saved memory, and a training run took roughly 3 minutes, which let us try changes quickly. We then exported the result as a Q4_K_M GGUF file so it can be run easily with Ollama.

**Base model and why:** We used `unsloth/Llama-3.1-8B-Instruct`. It is already tuned to follow instructions and system prompts, and it handles several languages, which fits our mix of English and Malay messages.

**Evidence:** On the lecturer's benchmark, the untuned base model scored about 31%, while our tuned model reached 76% and cleared the 75% pass mark. On our own 30 test cases it scored 90%. If we had far more data, we would consider full fine-tuning or a higher LoRA rank instead.

### Settings
| Setting | Value |
|---|---|
| Base model | unsloth/Llama-3.1-8B-Instruct |
| Method | QLoRA (LoRA rank 16, alpha 16, dropout 0) |
| Epochs / steps | 3 epochs, 195 steps |
| Learning rate | 2e-4 (warmup 3 steps, linear decay) |
| Batch size | 2 |
| Optimizer | AdamW 8-bit |
| Max sequence length | 2048 |
| Tool | Unsloth Studio |
| Hardware | NVIDIA GeForce RTX 4090 |
| Training time | about 3 minutes 13 seconds |

The full list is in [`config/training_settings.md`](config/training_settings.md).

### Training curves
| Training loss | Evaluation loss |
|---|---|
| ![Training loss](assets/train_loss.png) | ![Evaluation loss](assets/eval_loss.png) |

Training loss fell quickly in the first 40 steps and ended at 0.0025. Evaluation loss fell from about 0.07 at step 20 to under 0.02 at the end, with a small rise between steps 60 and 100, then stayed flat. The very low training loss on a small dataset means the model may be fitting its training data closely, so the held-out test results are the numbers to trust. A screenshot of the whole run is in [`assets/training_graph.png`](assets/training_graph.png).

### Reproduce
```bash
git clone https://github.com/HunnyBunny09/llama-3.1-8b-triage-oracle.git
cd <repo>
pip install -r requirements.txt

1. Data: use `data/train_split_clean8.jsonl` and `data/val_split_clean8.jsonl` (or build a split from the class data with `scripts/make_splits.py`).
2. Training: in Unsloth Studio, choose `unsloth/Llama-3.1-8B-Instruct`, method QLoRA, these two files as training and validation data, and the settings in [`config/training_settings.md`](config/training_settings.md).
3. Export: in the Export tab, choose the run and the last checkpoint, then GGUF with `Q4_K_M`.
```

## Evaluation
```bash
[`scripts/auto_eval.py`](scripts/auto_eval.py) sends every test message to a served model with the system prompt, at temperature 0, and scores the answers. It also needs `score.py`, which is in `scripts/`.
```
Serve the tuned model, then score it:
```bash
ollama create triage -f serving/Modelfile
python scripts/auto_eval.py --test data/eval.jsonl --ollama triage --out results
```

To compare with the untuned model on the same cases, score the base model first, then pass its predictions in:
```bash
ollama pull llama3.1:8b
python scripts/auto_eval.py --test data/eval.jsonl --ollama llama3.1:8b --out results_base
python scripts/auto_eval.py --test data/eval.jsonl --ollama triage --base-pred results_base/predictions.jsonl --out results
```

The report and predictions are in [`results/`](results/).
**Error analysis**

| Message | Expected | Predicted | Why |
|---|---|---|---|
| | | | |

## Repository structure
```
.
├── README.md
├── LICENSE
├── requirements.txt
├── assets/       graphs and images
├── config/       training settings
├── data/         datasets and system prompt
├── scripts/      data preparation, training, evaluation
├── serving/      Modelfile and serve commands
└── results/      predictions and reports
```

## Limitations
- **Missed escalations.** On the lecturer's benchmark, needs_human recall was 85%, so some messages that needed a person were not flagged. Always keep a human in the loop. On our own 30 cases recall was 100%, but that set is too small to rely on.
- **Small own test set.** We only have 30 cases, and each one is worth 3 points. Differences of a few points are just noise.
- **Weaker on hard cases.** Hard cases scored 79% on the leaderboard and 87% on our own tests. On our cases, category was the weakest field, mostly for Malay messages and messages that mention two topics.
- **Limited comparison with the untuned model.** We only have its overall leaderboard score (about 31%). We do not have its scores for each field.
- **Needs its system prompt.** Without it, the model replies in normal chat text instead of JSON. We did not test other prompts.
- **Categories that overlap.** Some labels are close to each other (billing vs general enquiry, return vs delivery, exchange vs refund), so even two people might label the same message differently.
- **Small, partly AI-written training data.** There are only 514 examples, and we did not check the AI-written labels by hand. The model may get unusual phrasing, slang, other Malaysian languages or dialects, and long or multi-issue messages wrong.
- **Quantised model.** We only published the Q4_K_M GGUF and did not test it separately. 4-bit compression can lower quality a little compared with the full model.
- **Possible overfitting.** The final training loss is very low for such a small dataset, so the model may have memorised some training patterns.
- **Not for decisions without human review.** A wrong urgency or `needs_human` answer could delay help for a customer. Have a person review complaints, safety issues and legal threats, and do not send real customer data to the model without proper data handling.
## License
- Code: MIT (see [`LICENSE`](LICENSE)).
- Model: built on `unsloth/Llama-3.1-8B-Instruct` and subject to the [Llama 3.1 Community License](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/LICENSE). **Built with Llama.** The model name starts with "Llama", and the Hugging Face repository includes the licence and the `Notice` file.
- Data: class data remains subject to the course's permissions; the rows we added are CC BY 4.0.

## Acknowledgements
Our course instructors, Meta (Llama 3.1) and Unsloth.


## Authors
Github [https://github.com/HunnyBunny09/llama-3.1-8b-triage-oracle]
Hugging Face [@HannHamidi] [https://huggingface.co/HannHamidi/Llama-3.1-8B-Instruct__project-oracle_10-GGUF]
