"""Une las 7 voces con el video sin voz y deja GE703_EF_Video_G2_CocaCola.mp4 (máx. 5:00).

Uso:  python armar_video_final.py <carpeta_con_audios> [video_sin_voz.mp4]
Los audios se reconocen por el número de tramo en el nombre (tramo1_..., tramo2_..., ...), en cualquier formato.
Cada voz se recorta de silencios al inicio y al final, se acelera hasta 8 % si no entra en su tramo, se normaliza
y se coloca al inicio de su tramo (con 0,4 s de respiro). Requiere ffmpeg y ffprobe en el PATH.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

TRAMOS = [(1, 0, 50), (2, 50, 65), (3, 115, 65), (4, 180, 60), (5, 240, 15), (6, 255, 25), (7, 280, 15)]
TOTAL = 295
RESPIRO = 0.4
MAX_ACELERA = 1.08


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def limpiar(origen, destino, tempo=1.0):
    filtros = ["silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15",
               "areverse", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.25", "areverse",
               "highpass=f=80", "loudnorm=I=-16:TP=-1.5:LRA=11"]
    if tempo != 1.0:
        filtros.insert(4, f"atempo={tempo:.4f}")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origen), "-af", ",".join(filtros), "-ar", "48000",
                    "-ac", "1", str(destino)], check=True)


def main():
    carpeta = Path(sys.argv[1])
    aqui = Path(__file__).resolve().parent
    video = Path(sys.argv[2]) if len(sys.argv) > 2 else aqui / "GE703_EF_Video_G2_CocaCola_SIN_VOZ.mp4"
    salida = carpeta / "GE703_EF_Video_G2_CocaCola.mp4"
    audios = {}
    for f in carpeta.iterdir():
        m = re.search(r"tramo\s*_?(\d)", f.stem, re.I)
        if m and f.is_file() and f.suffix.lower() != ".mp4":
            audios[int(m.group(1))] = f
    faltan = [n for n, _, _ in TRAMOS if n not in audios]
    if faltan:
        print("Aviso: faltan audios de los tramos", faltan, "(quedan en silencio)")
    tmp = Path(tempfile.mkdtemp())
    entradas, filtros = [], []
    for n, inicio, dur in TRAMOS:
        if n not in audios:
            continue
        limpio = tmp / f"t{n}.wav"
        limpiar(audios[n], limpio)
        d = duracion(limpio)
        disponible = dur - RESPIRO - 0.3
        if d > disponible:
            tempo = min(d / disponible, MAX_ACELERA)
            limpiar(audios[n], limpio, tempo)
            d = duracion(limpio)
            aviso = "  ¡sigue largo! recórtenlo o hablen más rápido" if d > disponible + 0.05 else ""
            print(f"Tramo {n}: acelerado x{tempo:.3f} → {d:.1f} s de {dur} s{aviso}")
        else:
            print(f"Tramo {n}: {d:.1f} s de {dur} s")
        k = len(entradas) // 2 + 1
        entradas += ["-i", str(limpio)]
        ms = int((inicio + RESPIRO) * 1000)
        filtros.append(f"[{k}]atrim=0:{disponible + 0.3:.2f},adelay={ms}|{ms}[a{k}]")
    if not entradas:
        sys.exit("No hay audios.")
    mezcla = "".join(f"[a{k}]" for k in range(1, len(entradas) // 2 + 1))
    filtros.append(f"{mezcla}amix=inputs={len(entradas)//2}:normalize=0,apad,atrim=0:{TOTAL}[voz]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video)] + entradas +
                   ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[voz]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-t", str(TOTAL), "-movflags", "+faststart", str(salida)], check=True)
    print("Listo:", salida, f"({duracion(salida):.1f} s)")


if __name__ == "__main__":
    main()
