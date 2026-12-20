import os
import re
import subprocess
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

TARGET_SECONDS = 7200  # 2 saat
VIDEO_EXTS = (".mp4", ".mov", ".mkv", ".webm")

# Dosya adındaki anahtar kelimeye göre otomatik yüksek tıklamalı SEO paketi
SEO_PRESETS = [
    (
        ("snow", "winter", "blizzard", "kar"),
        "❄️ Cozy Snowy Cabin Fireplace (2 HOURS) | Crackling Fire Sounds for Sleep & Study",
        "Escape the freezing winter storm outside. Curl up beside this warm glowing stone fireplace while soft snow falls in the quiet night. Pure crackling wood fire sounds—no music, no talking—ideal for deep sleep, studying, reading, or turning your TV into a relaxing winter retreat.",
        ["snowy cabin fireplace", "winter fireplace", "cozy fireplace", "fireplace sounds for sleep", "crackling fire sounds", "snowstorm ambience", "winter ambience", "no music fireplace", "study ambience", "relaxing fireplace", "2 hour fireplace", "fireplace tv background", "warm hearth", "wood fire crackling", "asmr fire"],
        "#fireplace #winterfireplace #cozyambience #sleepsounds #cracklingfire",
    ),
    (
        ("rain", "storm", "yagmur", "thunder"),
        "🌧️ Cozy Fireplace & Rain Sounds (2 HOURS) | Crackling Fire for Deep Sleep & Focus",
        "Listen to the calming blend of gentle rain tapping on the window and a warm crackling wood fireplace. No music, no sudden loud noises—crafted to help you fall asleep faster, focus while studying or working, and calm a busy mind.",
        ["fireplace and rain", "rain and fireplace sounds", "cozy fireplace", "sleep sounds", "crackling fire", "rain sounds for sleeping", "study ambience", "focus ambience", "no music fireplace", "storm ambience", "relaxing fire", "2 hour fireplace", "night ambience", "asmr rain fire", "cabin rain"],
        "#fireplace #rainandfireplace #sleepsounds #studyambience #relaxing",
    ),
    (
        ("library", "book", "study", "office", "kutuphane"),
        "📚 Cozy Old Library Fireplace (2 HOURS) | Warm Crackling Fire for Studying & Reading",
        "Step into a quiet wooden library lit only by golden embers and warm candlelight. This 2-hour crackling fireplace ambience creates the perfect distraction-free atmosphere for deep studying, reading, writing, or late-night focus.",
        ["library fireplace", "study fireplace", "dark academia ambience", "cozy fireplace", "reading ambience", "crackling fire sounds", "no music fireplace", "focus background", "study with me ambience", "warm fireplace", "2 hour fireplace", "relaxing fire", "bookshop ambience", "asmr crackling fire", "quiet study room"],
        "#studyambience #libraryfireplace #darkacademia #reading #cozyfireplace",
    ),
    (
        ("camp", "forest", "woods", "orman", "kamp"),
        "🌲 Night Campfire in the Forest (2 HOURS) | Crackling Wood Fire Sounds for Sleep",
        "Unwind beneath the stars beside a glowing campfire deep in the quiet forest. Pure natural crackling wood and soft night ambience with no music—perfect for stress relief, meditation, deep sleep, and calm evenings.",
        ["campfire sounds", "forest campfire", "night campfire", "crackling campfire", "sleep sounds", "nature sounds for sleeping", "no music campfire", "wood fire sounds", "camping ambience", "relaxing fire", "2 hour campfire", "outdoor fire", "asmr campfire", "deep sleep ambience", "forest night"],
        "#campfire #forestambience #sleepsounds #cracklingfire #relaxing",
    ),
    (
        ("christmas", "holiday", "noel", "yilbasi"),
        "🎄 Cozy Christmas Fireplace (2 HOURS) | Warm Crackling Fire & Holiday Ambience",
        "Bring warm holiday magic to your living room. Soft twinkling lights, glowing embers, and natural crackling firewood—no music, no interruptions—ideal for family dinners, TV background, reading, or peaceful holiday nights.",
        ["christmas fireplace", "holiday fireplace", "cozy christmas ambience", "crackling fire sounds", "fireplace tv background", "no music fireplace", "winter holiday ambience", "warm fireplace", "2 hour fireplace", "relaxing christmas", "cozy living room", "wood fire crackling", "festive ambience", "sleep sounds", "christmas eve"],
        "#christmasfireplace #cozychristmas #fireplace #holidayambience #cracklingfire",
    ),
]

DEFAULT_PRESET = (
    "🔥 Cozy Stone Fireplace (2 HOURS) | Crackling Fire Sounds for Sleep & Relaxation",
    "Slow down and enjoy the warmth of a glowing stone hearth fireplace with crisp, natural crackling firewood sounds. No music, no talking—made for deep sleep, studying, reading, meditation, or running smoothly as a cozy TV background.",
    ["cozy fireplace", "fireplace sounds", "crackling fire sounds", "fireplace for sleep", "no music fireplace", "relaxing fireplace", "2 hour fireplace", "study ambience", "fireplace tv background", "wood fire crackling", "warm hearth", "sleep sounds", "stress relief", "asmr fireplace", "calm ambience"],
    "#fireplace #cozyfireplace #cracklingfire #sleepsounds #relaxing",
)


def build_seo_pack(clip: Path) -> tuple[str, str, list[str]]:
    name_low = clip.stem.lower()
    for keywords, title, hook_desc, tags, hashtags in SEO_PRESETS:
        if any(k in name_low for k in keywords):
            desc = (
                f"{hook_desc}\n\n"
                "Best for:\n"
                "• Deep sleep & insomnia relief\n"
                "• Studying, reading & deep work\n"
                "• Cozy living room TV background\n\n"
                "Note: Ambient visuals created with AI-assisted tools.\n\n"
                f"{hashtags}"
            )
            return title, desc, tags

    title, hook_desc, tags, hashtags = DEFAULT_PRESET
    desc = (
        f"{hook_desc}\n\n"
        "Best for:\n"
        "• Deep sleep & insomnia relief\n"
        "• Studying, reading & deep work\n"
        "• Cozy living room TV background\n\n"
        "Note: Ambient visuals created with AI-assisted tools.\n\n"
        f"{hashtags}"
    )
    return title, desc, tags


def get_duration(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def has_audio(path: Path) -> bool:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=index",
            "-of",
            "csv=p=0",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return bool(res.stdout.strip())


def build_two_hour_video(src: Path, out_mp4: Path, target_sec: int = TARGET_SECONDS) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    dur = get_duration(src)
    if dur < 1.5:
        raise RuntimeError(f"Klip çok kısa: {dur:.2f}s")

    master_loop = out_mp4.parent / "master_loop.mp4"
    xf = min(1.0, max(0.3, dur * 0.15))
    offset = dur - xf
    audio_ok = has_audio(src)

    if audio_ok:
        fc = (
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,setsar=1,fps=30,format=yuv420p,split=2[v1][v2];"
            f"[v1]trim=0:{dur:.3f},setpts=PTS-STARTPTS[a];"
            f"[v2]trim=0:{dur:.3f},setpts=PTS-STARTPTS[b];"
            f"[a][b]xfade=transition=fade:duration={xf:.3f}:offset={offset:.3f}[v];"
            f"[0:a]aresample=44100,asplit=2[a1][a2];"
            f"[a1][a2]acrossfade=d={xf:.3f}:c1=tri:c2=tri[au]"
        )
        cmd_master = [
            "ffmpeg", "-y", "-i", str(src),
            "-filter_complex", fc,
            "-map", "[v]", "-map", "[au]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            str(master_loop),
        ]
    else:
        fc = (
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,"
            f"crop=1920:1080,setsar=1,fps=30,format=yuv420p,split=2[v1][v2];"
            f"[v1]trim=0:{dur:.3f},setpts=PTS-STARTPTS[a];"
            f"[v2]trim=0:{dur:.3f},setpts=PTS-STARTPTS[b];"
            f"[a][b]xfade=transition=fade:duration={xf:.3f}:offset={offset:.3f}[v]"
        )
        cmd_master = [
            "ffmpeg", "-y", "-i", str(src),
            "-filter_complex", fc,
            "-map", "[v]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
            "-pix_fmt", "yuv420p",
            "-an",
            str(master_loop),
        ]

    print(f"[FFmpeg] Master döngü hazırlanıyor ({dur:.1f}s -> xfade {xf:.2f}s)...")
    subprocess.run(cmd_master, check=True)

    print(f"[FFmpeg] {target_sec // 3600} saatlik video birleştiriliyor (-c copy)...")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", str(master_loop),
            "-t", str(target_sec),
            "-c", "copy",
            "-movflags", "+faststart",
            str(out_mp4),
        ],
        check=True,
    )
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[FFmpeg] Hazır: {out_mp4} ({size_mb:.1f} MB)")


def upload_to_youtube(video_path: Path, title: str, description: str, tags: list[str]) -> str:
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"].strip(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"].strip(),
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"].strip(),
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": "22",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(str(video_path), chunksize=16 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"[YouTube] Yükleme: %{int(status.progress() * 100)}")
    return resp["id"]


def main() -> None:
    if os.path.exists("used_flow_clips.txt"):
        os.remove("used_flow_clips.txt")

    inbox = Path("flow_clips") / "inbox"
    if not inbox.is_dir():
        print("Stokta klip yok (flow_clips/inbox klasörü bulunamadı).")
        return

    clips = [
        p for p in sorted(inbox.iterdir())
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS and p.stat().st_size > 0
    ]
    if not clips:
        print("Stokta klip yok — flow_clips/inbox/ içine yeni şömine klibi ekle.")
        return

    src = clips[0]
    print(f"[Seçildi] {src.as_posix()}")

    out_mp4 = Path("output") / "fireplace_2h.mp4"
    build_two_hour_video(src, out_mp4, target_sec=TARGET_SECONDS)

    title, description, tags = build_seo_pack(src)
    print(f"[SEO] Başlık: {title}")
    print(f"[SEO] Etiket sayısı: {len(tags)}")

    vid_id = upload_to_youtube(out_mp4, title, description, tags)
    print("Uploaded Fireplace Video ID:", vid_id)

    Path("used_flow_clips.txt").write_text(src.as_posix() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
