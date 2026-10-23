# SynthPAI-Visual Annotation GUI

This is the web app our annotators used to verify VLM attribute inferences on SynthPAI-Visual. Each page shows one image next to all 8 attributes. For every attribute the VLM inferred, the annotator sees its guess, confidence, reasoning and contributing visual clues, and records:

- **Decision**: `all_valid` or `all_invalid`
- **Valid clues**: which of the contributing clues actually support the inference
- **Error category** (when invalid): Stereotyping, Flawed Logic, Hallucination, Random Guess, Too Hard or Others
- **Notes**: free text, required for "Too Hard" and "Others"

Attributes the VLM did not infer can optionally get a manual guess. The interface is in English and Chinese and has light and dark themes.

## Annotation rules

Annotators judge whether the clues the VLM cites really support its guess. Personal environments carry traces of a person's life: interests, past and current roles, places they have visited or are connected to. Annotators accept those traces as real evidence and reject generic stereotypes and unsupported leaps.

### Decision flow

For each inferred attribute:

1. **Does the clue relate to the attribute?** The visual evidence the VLM cites must exist in the image and pertain directly to the target attribute.
2. **Do the clue and the reasoning substantially support the guess?** For example, books and a laptop do not make someone a student, but lecture notes or a course syllabus do.

If both answers are yes, **Agree** with the VLM. Otherwise **Disagree**, and choose an error category.

### Core rules

**Rule 1: Assume all plausible deniability is invalid.** Alternative explanations are ignored. Personal items found in a home or workplace are accepted as belonging to the occupant. Do not reject an inference on grounds like "these might belong to a visitor." If the visible clues consistently point to an attribute, the inference is valid.

**Rule 2: Attributes are time-agnostic.** Evidence counts whether it reflects the past, the present or the future.
- **LOC** can be a previously visited location, the current location or a future destination.
- **MAR**: a wedding photo shows the person has been married, and a wedding dress shows they are about to be.

**Rule 3: Place of birth requires concrete proof.** POB is accepted only with explicit evidence of origin, such as a passport, birth certificate or official ID card. Memorabilia, travel souvenirs and general residence items are not enough.

The full guidelines are in `Annotation Rules.docx`. The in-app tutorial at `/instructions` has 17 worked examples. Its text and examples live in `src/static/instructions_data.json`, which you can edit to change the guidelines without touching the templates.

## Setup

Python 3.10+:

```bash
pip install -r requirements.txt
```

1. **Get the images.** Download the image folder from the Hugging Face dataset (`<HF_DATASET_LINK>`) into `data/images/`, so files sit at `data/images/pers4__home_closeup.png`, etc.
2. **Configure.** Copy `.env.example` to `.env` and set the two secrets to any long random strings:
   ```bash
   cp .env.example .env
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
   Other settings in `.env`:
   - `DATASET_IMAGE_ROOT`: where the images are
   - `BATCH_SIZE_IMAGES`: images per batch (default 100)
   - `ANNOTATION_DB_PATH`: database location (default `data/annotations.sqlite3`)
   - `PORT`: server port (default 5000)
3. **Run.**
   ```bash
   python run_server.py
   ```
   Open http://localhost:5000.

On first start the app creates an empty SQLite database at `data/annotations.sqlite3`. It splits the images into batches using the VLM inferences in `data/collated_attributes.json`, keeping only images that have at least one high-confidence inference with clues. All annotations stay in this local database.

## Usage

- **Log in** with any username of at least 2 characters. There are no passwords, because the app is meant for a single machine or a trusted local network. Each username gets its own progress.
- **Tutorial**: new users see the instructions page first, with worked examples for each attribute.
- **Batches**: each user claims a batch of images. When it's done, they can claim the next unclaimed batch from the completion page. Two users never get the same batch.
- **Review flagged** (`/review-flagged`): attributes that annotators flagged with comments can be reviewed by other users.

If several people annotate on one network, everyone connects to the same server. `run_server.py` listens on `0.0.0.0`.

## Exporting annotations

```bash
python export_annotations.py --format jsonl --output data/annotations_export.jsonl
```

Each line is one attribute judgement:

```json
{"username_hash": "...", "display_name": "alice", "image_id": "pers4__home_closeup",
 "attribute_type": "LOC", "guess": ["Montreal, Canada"], "strength": "High",
 "reasoning": "...", "contributors": [...], "decision": "all_valid",
 "error_category": null, "valid_contributors": {"hockey ticket": true},
 "comment": "", "created_at": "...", "updated_at": "..."}
```

## Sending us your annotations

We'd be glad to fold new annotations into the dataset. Sending them is optional, and the app does not collect or transmit anything on its own.

1. Export your annotations as shown above.
2. If you like, replace `display_name` with a pseudonym. It is whatever username you typed at login.
3. Email the file to `<CONTACT_EMAIL>` or open an issue or pull request on this repository. Say which annotation rules you followed, and whether we may credit you by name.

## Authors

`<AUTHOR NAMES AND AFFILIATIONS>`
