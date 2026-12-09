"""Voz opcional e local. O microfone só é aberto por pedido explícito."""
import json
from pathlib import Path


def falar(texto):
    try:
        import pyttsx3
    except ImportError as erro:
        raise RuntimeError("Instale pyttsx3 para ativar a fala.") from erro
    motor = pyttsx3.init()
    try:
        motor.say(texto[:1500])
        motor.runAndWait()
    finally:
        motor.stop()


def ouvir(caminho_modelo):
    try:
        import sounddevice
        import vosk
    except ImportError as erro:
        raise RuntimeError("Instale vosk e sounddevice para usar o microfone.") from erro
    if not caminho_modelo or not Path(caminho_modelo).is_dir():
        raise RuntimeError("Configure a pasta de um modelo Vosk local em português.")
    modelo = vosk.Model(str(caminho_modelo))
    reconhecedor = vosk.KaldiRecognizer(modelo, 16000)
    partes = []
    # Cinco segundos de captura, sem escuta contínua e sem gravação em disco.
    with sounddevice.RawInputStream(samplerate=16000, channels=1, dtype="int16") as fluxo:
        for _ in range(20):
            audio, perdeu = fluxo.read(4000)
            if perdeu:
                raise RuntimeError("O microfone perdeu amostras. Tente de novo.")
            if reconhecedor.AcceptWaveform(bytes(audio)):
                partes.append(json.loads(reconhecedor.Result()).get("text", ""))
    partes.append(json.loads(reconhecedor.FinalResult()).get("text", ""))
    return " ".join(p for p in partes if p).strip()
