"""Tek komutla Shorts: şablon json -> cümle cümle ses (Edge TTS, en-US-AndrewNeural) -> motor -> video.
Kullanım: python uret.py konu.json cikti.mp4 [--ses en-US-AndrewNeural] [--muzik dosya.mp3]"""
import argparse, asyncio, json, os, subprocess, sys, tempfile

KOK = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOK, "motor"))
import motor  # noqa: E402
import edge_tts  # noqa: E402

BOSLUK = 0.15


async def seslendir(metin, ses, yol):
    proxy = os.environ.get("HTTPS_PROXY") or None
    for i in range(4):
        try:
            await edge_tts.Communicate(metin, ses, proxy=proxy, rate="+4%").save(yol)
            if os.path.getsize(yol) > 1000:
                return
        except Exception as e:
            son = e
        await asyncio.sleep(2 + 2 * i)
    raise RuntimeError(f"ses üretilemedi: {metin[:40]}")


def sure(yol):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True).stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("konu"); ap.add_argument("cikti")
    ap.add_argument("--ses", default="en-US-AndrewNeural"); ap.add_argument("--muzik")
    a = ap.parse_args()
    konu = json.load(open(a.konu, encoding="utf-8"))
    tmp = tempfile.mkdtemp(prefix="ses_")
    parcalar, zam, t = [], [], 0.0
    for i, c in enumerate(konu["cumleler"]):
        p = os.path.join(tmp, f"{i:02d}.mp3")
        asyncio.run(seslendir(c, a.ses, p))
        # baş/son sessizliği kırp
        q = os.path.join(tmp, f"{i:02d}_k.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        "-ar", "48000", "-ac", "1", q], check=True)
        d = sure(q)
        zam.append([round(t, 3), round(t + d, 3)])
        t += d + BOSLUK
        parcalar.append(q)
    sessiz = os.path.join(tmp, "bos.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", str(BOSLUK), sessiz], check=True)
    liste = os.path.join(tmp, "liste.txt")
    with open(liste, "w") as f:
        for j, q in enumerate(parcalar):
            f.write(f"file '{q}'\n")
            if j < len(parcalar) - 1:
                f.write(f"file '{sessiz}'\n")
    anlatim = os.path.join(tmp, "anlatim.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", anlatim], check=True)
    konu["zamanlar"] = zam
    json.dump(konu, open(os.path.splitext(a.cikti)[0] + "_konu.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = motor.uret(konu, a.cikti, anlatim, a.muzik)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
