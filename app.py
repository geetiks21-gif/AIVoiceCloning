"""VoiceClone Studio — free, local voice cloning with studio-quality cleanup.

Run:  python app.py   then open http://127.0.0.1:7860
"""
import os
import tempfile

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")

import gradio as gr

import voice_engine as ve

CONSENT = ("I confirm this is my own voice, or I have the speaker's clear permission to clone it, "
           "and I won't use it to impersonate or mislead anyone.")

TIPS = """
**For the clearest clone:** record 30–60 seconds of natural, energetic speech in a quiet, soft room
(curtains, a wardrobe of clothes), phone 15–20 cm from your mouth, fans and AC off.

Every generated file carries Resemble AI's inaudible **Perth watermark** marking it as AI-generated.
When you publish, label it as an AI voiceover.
"""


def run_clone(reference, script, energy, pace, pronunciations, clean_ref, tidy, studio, consent,
              progress=gr.Progress()):
    if not consent:
        raise gr.Error("Please tick the consent box first.")
    if not reference:
        raise gr.Error("Upload or record a voice sample (10–60 seconds).")
    wav, srt, secs = ve.clone_and_speak(reference, script, energy, pace, pronunciations,
                                        clean_ref, tidy, studio, progress=progress)
    srt_path = os.path.join(os.path.dirname(wav), "captions.srt")
    with open(srt_path, "w", encoding="utf-8") as f:
        f.write(srt)
    return wav, srt_path, f"Done: {secs} seconds of speech."


def run_enhance(audio, strength):
    if not audio:
        raise gr.Error("Upload a recording to clean up.")
    out = os.path.join(tempfile.mkdtemp(prefix="vcs_"), "enhanced.wav")
    ve.enhance_file(audio, out, "studio" if strength.startswith("Studio") else "light")
    return out


with gr.Blocks(title="VoiceClone Studio") as demo:
    gr.Markdown("# 🎙️ VoiceClone Studio\nClone a voice from a short sample, generate narration, "
                "and polish it to studio quality. Free, open-source, and it runs on your own computer.")
    with gr.Tab("Clone & generate"):
        with gr.Row():
            with gr.Column():
                ref = gr.Audio(label="Voice sample (10–60 s)", type="filepath", sources=["upload", "microphone"])
                script = gr.Textbox(label="Script", lines=8, placeholder="Type or paste what the voice should say…")
                pron = gr.Textbox(label="Pronunciation fixes (optional, one per line)", lines=2,
                                  placeholder="Geetika = Geethikaa")
                energy = gr.Slider(0.25, 1.5, value=0.8, step=0.05, label="Energy / expressiveness")
                pace = gr.Slider(0.2, 0.8, value=0.35, step=0.05, label="Pacing (lower = livelier)")
                with gr.Row():
                    clean_ref = gr.Checkbox(True, label="Clean the sample first")
                    tidy = gr.Checkbox(True, label="Shorten long pauses")
                    studio = gr.Checkbox(True, label="Studio enhancement")
                consent = gr.Checkbox(False, label=CONSENT)
                go = gr.Button("Generate voice", variant="primary")
            with gr.Column():
                out_audio = gr.Audio(label="Result", type="filepath")
                out_srt = gr.File(label="Captions (.srt), timed to the speech")
                status = gr.Markdown()
                gr.Markdown(TIPS)
        go.click(run_clone, [ref, script, energy, pace, pron, clean_ref, tidy, studio, consent],
                 [out_audio, out_srt, status])
    with gr.Tab("Enhance a recording"):
        gr.Markdown("Clean up any voice recording: noise, hum, muddiness, harsh 's' sounds, uneven volume.")
        src = gr.Audio(label="Recording", type="filepath", sources=["upload", "microphone"])
        strength = gr.Radio(["Studio (voiceover)", "Light (natural)"], value="Studio (voiceover)", label="Strength")
        btn = gr.Button("Enhance", variant="primary")
        enh = gr.Audio(label="Enhanced", type="filepath")
        btn.click(run_enhance, [src, strength], enh)

if __name__ == "__main__":
    demo.queue().launch(server_name="127.0.0.1", server_port=7860)
