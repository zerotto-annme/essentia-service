from fastapi import FastAPI, UploadFile, File, HTTPException
import tempfile
import os
import essentia.standard as es

app = FastAPI(title="Essentia Analysis Service")


@app.get("/")
def root():
    return {"status": "ok", "service": "essentia-analysis"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename or "")[1] or ".mp3"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        contents = await file.read()
        tmp.write(contents)
        temp_path = tmp.name

    try:
        audio = es.MonoLoader(filename=temp_path)()

        rhythm_extractor = es.RhythmExtractor2013(method="multifeature")
        bpm, _, _, _, _ = rhythm_extractor(audio)

        key_extractor = es.KeyExtractor()
        key, scale, strength = key_extractor(audio)

        mood = "bright" if scale == "major" else "dark"

        if bpm < 90:
            tempo_label = "slow"
        elif bpm < 120:
            tempo_label = "mid-tempo"
        else:
            tempo_label = "fast"

        interpretation = f"""
This track runs at {round(bpm)} BPM, which places it in the {tempo_label} range.
The key is {key} {scale}, giving it a {mood} emotional tone.
""".strip()

        return {
            "filename": file.filename,
            "bpm": float(bpm),
            "key": key,
            "scale": scale,
            "key_strength": float(strength),
            "mood": mood,
            "tempo_label": tempo_label,
            "interpretation": interpretation,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

