"""Narration synthesis with Indic-Mio (SPRING Lab, Apache-2.0).

Runs inside .venv-mio, never the main .venv (its torch/transformers pins differ).
Called as a subprocess by studio/narrate.py:

    .venv-mio/bin/python studio/tts_mio.py JOBS.json

JOBS.json: {"reference": "<wav for the voice>", "out_dir": "...",
            "jobs": [{"id": "S01_0", "text": "...", "tag": "fear", "seed": 7}, ...]}

Writes <out_dir>/<id>.wav (24 kHz mono) and prints one JSON line per job:
{"id", "seconds", "codes", "attempts"}.
"""
import json
import os
import sys

import soundfile as sf
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from miocodec import MioCodecModel, load_audio

MODEL = "SPRINGLab/Indic-Mio"
CODEC = "Aratako/MioCodec-25Hz-24kHz"
SPEECH_OFFSET = 151669          # first speech token id in the Mio vocabulary
SPEECH_VOCAB = 12800
TAGS = {"happy", "sad", "angry", "disgust", "fear", "surprise"}

# Speaking-rate sanity bounds (characters of text per second of audio). A
# sampled TTS run occasionally truncates or babbles; such a take falls outside
# these bounds and is regenerated with the next seed.
MIN_CPS, MAX_CPS = 6.0, 26.0


def main(job_path):
    spec = json.load(open(job_path))
    out_dir = spec["out_dir"]
    os.makedirs(out_dir, exist_ok=True)
    dev = "mps" if torch.backends.mps.is_available() else "cpu"

    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL, dtype=torch.float16).to(dev).eval()
    codec = MioCodecModel.from_pretrained(CODEC).eval().to(dev)
    sr = codec.config.sample_rate
    with torch.no_grad():
        voice = codec.encode(
            load_audio(spec["reference"], sample_rate=sr).to(dev)
        ).global_embedding

    for job in spec["jobs"]:
        text = job["text"].strip()
        tag = job.get("tag")
        prompt_text = f"{text} <{tag}>" if tag in TAGS else text
        chars = len(text.replace(" ", ""))
        seed = int(job.get("seed", 7))
        best = None
        for attempt in range(4):
            torch.manual_seed(seed + attempt * 101)
            prompt = tok.apply_chat_template(
                [{"role": "user", "content": prompt_text}],
                tokenize=False, add_generation_prompt=True)
            ids = tok(prompt, return_tensors="pt").to(dev)
            with torch.no_grad():
                out = model.generate(**ids, max_new_tokens=1500, do_sample=True,
                                     temperature=0.8, top_p=0.9)
            gen = out[0][ids["input_ids"].shape[1]:].tolist()
            codes = [t - SPEECH_OFFSET for t in gen
                     if SPEECH_OFFSET <= t < SPEECH_OFFSET + SPEECH_VOCAB]
            if not codes:
                continue
            with torch.no_grad():
                wav = codec.decode(
                    content_token_indices=torch.tensor(codes, device=dev),
                    global_embedding=voice)
            wav = wav.float().cpu().numpy().squeeze()
            secs = len(wav) / sr
            cps = chars / max(secs, 1e-3)
            best = (wav, secs, len(codes), attempt + 1)
            if MIN_CPS <= cps <= MAX_CPS:
                break
        if best is None:
            print(json.dumps({"id": job["id"], "error": "no speech generated"}),
                  flush=True)
            continue
        wav, secs, n, attempts = best
        sf.write(os.path.join(out_dir, f"{job['id']}.wav"), wav, sr)
        print(json.dumps({"id": job["id"], "seconds": round(secs, 3),
                          "codes": n, "attempts": attempts}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
