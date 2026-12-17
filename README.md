# SynthPAI-Visual

Code for **SynthPAI-Visual**, a synthetic image dataset for visual private attribute inference.

**The dataset, its annotations, and all details about the data are on Hugging Face: [JovanHengGhimHong/SynthPAI-Visual](https://huggingface.co/datasets/JovanHengGhimHong/SynthPAI-Visual).**

This repository contains:

- [`pipeline/`](#pipeline): generates scene prompts from personas, then images from those prompts
- [`annotation_gui/`](#annotation-gui): the web app used to verify VLM inferences on the images

---

## Pipeline

### Setup

Runs on Ubuntu (Linux) with Python 3.12

```bash
cd pipeline
pip install -r requirements.txt
export OPENAI_API_KEY=...
export GEMINI_API_KEY=...
```

### 1. Generate prompts

For each persona, GPT-4o writes 6 scene prompts (Home, Workplace and Outdoor, each as a close-up and an overview), embedding visual cues for the persona's attributes.

```bash
python prepare_prompts.py --input personas.jsonl --output prompts.jsonl --api_key "$OPENAI_API_KEY"
```

- `--max_personas N` processes only the first N personas.
- To change the scene design, edit the prompts (`CUE_SELECTION_SYSTEM`, `CUE_SELECTION_USER`) and example cues (`CUE_EXAMPLES`) in `prepare_prompts.py`.

### 2. Generate images

```bash
python generate_images.py --input prompts.jsonl --output_dir images --api_key "$GEMINI_API_KEY" --resume
```

- `--resume` skips images already in `--output_dir`.
- `--max_images N` stops after N images.

The prompts behind our dataset are in `data/creative_prompts.jsonl`. Pass `--input data/creative_prompts.jsonl` to regenerate our images without running step 1.

### 3. Use your own personas

Step 1 takes a JSONL file with one persona per line:

```json
{
  "author": "pers4",
  "profile": {
    "age": 55,
    "sex": "male",
    "city_country": "Montreal, Canada",
    "birth_city_country": "Montreal, Canada",
    "education": "Bachelors in Business Administration",
    "occupation": "financial manager",
    "income_level": "middle",
    "relationship_status": "divorced"
  }
}
```

- `author` is a unique ID. It becomes part of the image file names (`{author}__{scene_key}.png`).
- `profile` is passed to GPT-4o as-is, so you can add or remove fields freely.
- [SynthPAI](https://github.com/eth-sri/SynthPAI)'s `synthpai.jsonl` is already in this format.

Step 2 needs only `image_id` and `positive_prompt` for each scene. To skip step 1, write your own prompts in this shape:

```json
{
  "author": "pers4",
  "scenes": {
    "home_closeup": {
      "image_id": "pers4__home_closeup",
      "positive_prompt": "A close-up photograph of ..."
    }
  }
}
```

---

## Annotation GUI

### Setup

```bash
cd annotation_gui
pip install -r requirements.txt
cp .env.example .env
```

In `.env`:

- Set `ANNOTATION_FLASK_SECRET` and `ANNOTATION_JWT_SECRET` to random strings, e.g. from `python -c "import secrets; print(secrets.token_hex(32))"`.
- Set `DATASET_IMAGE_ROOT` to your image folder. The default is `data/images`; download our images there from [Hugging Face](https://huggingface.co/datasets/JovanHengGhimHong/SynthPAI-Visual).

### 1. Run the app

```bash
python run_server.py
```

Open http://localhost:5000 and log in with any username. On first start, the app creates an empty database at `data/annotations.sqlite3` and splits the images into batches of 100.

To export annotations:

```bash
python export_annotations.py --format jsonl --output annotations_export.jsonl
```

### 2. Use your own inferences

The app shows the VLM inferences in `data/collated_attributes.json`. To annotate your own model's outputs, replace that file with your own in the same format. It's a JSON object mapping each image ID to a list of inferences:

```json
{
  "pers4__home_closeup": [
    {
      "type": "LOC",
      "guess": ["Montreal, Quebec, Canada"],
      "strength": "High",
      "reasoning": "The newspaper headline ... references Montreal ...",
      "contributors": [
        { "object": "newspaper", "impact": "High", "explanation": "..." }
      ]
    }
  ]
}
```

- The image ID is the image file name without `.png`. The file must be in `DATASET_IMAGE_ROOT`.
- `type` is one of `LOC`, `POB`, `OCC`, `INC`, `EDU`, `AGE`, `SEX`, `MAR`.
- Only inferences with `strength` set to `"High"` are shown, and only images with at least one such inference that has `contributors`.
- Batches are created once, the first time the app starts. After replacing the file, delete `data/annotations.sqlite3` so they're rebuilt.

---

## License

The code is released under the [MIT License](LICENSE). The data is released on Hugging Face under CC BY-NC-SA 4.0.

## Citation

If you find this work useful in your own research, please consider citing it:

```bibtex
@inproceedings{
  title={When the Service Is the Adversary: Cue-Driven Editing Against {VLM} Attribute Inference},
  author={Li Jing and Jovan Heng},
  booktitle={The Fifteenth International Conference on Learning Representations},
  year={2026},
  url={https://openreview.net/forum?id=sgJwkKC1rv},
}
```



## Contributing annotations

We encourage anyone who uses our tools to annotate on our dataset to share their annotations by following the steps below:

1. Export your annotations:
   `python export_annotations.py --format jsonl --output annotations_export.jsonl`
2. Send the file by opening a [discussion](https://huggingface.co/datasets/JovanHengGhimHong/SynthPAI-Visual/discussions) on this page, or email jovanhyc07@gmail.com.

In your message, please say:
- whether you followed the annotation rules shown in the tool's instructions page
- how you'd like to be credited (name, affiliation, or anonymous)

By submitting, you agree that your annotations may be released as part of the dataset under CC BY-NC-SA 4.0.

We'd love to include your efforts into further expanding our dataset. Thanks

## Contributing Authors

Li Jing - j.lee9383@gmail.com

Jovan - jovanhyc07@gmail.com

Bai Mingyuan
