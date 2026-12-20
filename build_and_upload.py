import os
import subprocess
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from PIL import Image, ImageDraw, ImageFont

TARGET_SECONDS = 7200  # 2 saat
INTRO_SECONDS = 10     # İlk 10 saniyede sol alt köşede zarif Subscribe rozeti
OUTRO_SECONDS = 12     # Son 12 saniyede Like & Subscribe kapanış kartı
SLOW_FACTOR = 1.45     # Ateş hızını ~%30 yavaşlatır (1.0 = normal, 1.45 = sakin ve doğal)
VIDEO_EXTS = (".mp4", ".mov", ".mkv", ".webm")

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
    (
        ("castle", "tavern", "medieval", "sato"),
        "🏰 Medieval Stone Castle Fireplace (2 HOURS) | Crackling Hearth Sounds for Reading & Sleep",
        "Step inside a quiet medieval stone hall beside a massive arched hearth fireplace. Deep warm embers and natural crackling firewood echoing softly—no music, no talking—ideal for reading, fantasy writing, deep focus, or peaceful sleep.",
        ["medieval fireplace", "castle fireplace", "tavern ambience", "stone hearth fireplace", "cozy fireplace", "crackling fire sounds", "no music fireplace", "reading ambience", "sleep sounds", "fantasy ambience", "2 hour fireplace", "relaxing fireplace", "fireplace tv background", "wood fire crackling", "asmr fire"],
        "#medievalfireplace #castleambience #cozyfireplace #cracklingfire #sleepsounds",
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
                "Enjoying the warmth? Hit Like and Subscribe to Ember Nights for new cozy fireplaces every week.\n\n"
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
        "Enjoying the warmth? Hit Like and Subscribe to Ember Nights for new cozy fireplaces every week.\n\n"
        "Note: Ambient visuals created with AI-assisted tools.\n\n"
        f"{hashtags}"
    )
    return title, desc, tags


def _load_fonts(main_sz: int, sub_sz: int):
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(font_path):
        return ImageFont.truetype(font_path, main_sz), ImageFont.truetype(font_path, sub_sz)
    d = ImageFont.load_default()
    return d, d


def create_intro_badge(out_png: Path) -> None:
    """Sol alt köşede küçük, zarif, rahatsız etmeyen ilk 10 saniye rozeti."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_main, font_sub = _load_fonts(28, 20)
    x1, y1 = 68, h - 168
    box_w, box_h = 560, 96
    x2, y2 = x1 + box_w, y1 + box_h

    draw.rounded_rectangle(
        [x1, y1, x2, y2],
        radius=18,
        fill=(18, 12, 8, 185),
        outline=(235, 175, 85, 210),
        width=2,
    )
    draw.rounded_rectangle(
        [x1 + 14, y1 + 18, x1 + 20, y2 - 18],
        radius=3,
        fill=(245, 180, 75, 240),
    )
    draw.text((x1 + 36, y1 + 18), "EMBER NIGHTS", font=font_main, fill=(255, 224, 170, 245))
    draw.text((x1 + 36, y1 + 54), "Subscribe for weekly cozy fireplaces  •  No music", font=font_sub, fill=(235, 225, 210, 220))
    img.save(out_png)


def create_outro_badge(out_png: Path) -> None:
    """Son 12 saniyede ortada zarif Like & Subscribe kapanış kartı."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_main, font_sub = _load_fonts(42, 26)
    box_w, box_h = 820, 150
    x1 = (w - box_w) // 2
    y1 = h - 220
    x2 = x1 + box_w
    y2 = y1 + box_h

    draw.rounded_rectangle(
        [x1, y1, x2, y2],
        radius=26,
        fill=(18, 12, 8, 210),
        outline=(235, 175, 85, 235),
        width=3,
    )

    line1 = "LIKE  •  SUBSCRIBE"
    line2 = "EMBER NIGHTS  —  NEW FIREPLACES EVERY WEEK"
    b1 = draw.textbbox((0, 0), line1, font=font_main)
    b2 = draw.textbbox((0, 0), line2, font=font_sub)

    draw.text(((w - (b1[2] - b1[0])) // 2, y1 + 32), line1, font=font_main, fill=(255, 222, 165, 255))
    draw.text(((w - (b2[2] - b2[0])) // 2, y1 + 92), line2, font=font_sub, fill=(235, 225, 210, 230))
    img.save(out_png)


def get_duration(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def has_audio(path: Path) -> bool:
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "a",
            "-show_entries", "stream=index",
            "-of", "csv=p=0",
            str(path),
        ],
        capture_output=True, text=True, check=True,
    )
    return bool(res.stdout.strip())


def _render_overlay_segment(master_loop: Path, badge_png: Path, out_mp4: Path, seg_sec: int, fade_out: bool, audio_ok: bool) -> None:
    if fade_out:
        fade_out_st = max(2.0, seg_sec - 1.5)
        ov_filter = (
            f"[1:v]format=rgba,fade=t=in:st=1.0:d=1.2:alpha=1,"
            f"fade=t=out:st={fade_out_st:.1f}:d=1.2:alpha=1[ov];[0:v][ov]overlay=0:0[v]"
        )
    else:
        ov_filter = "[1:v]format=rgba,fade=t=in:st=1.0:d=1.2:alpha=1[ov];[0:v][ov]overlay=0:0[v]"

    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", str(master_loop),
        "-loop", "1", "-i", str(badge_png),
        "-filter_complex", ov_filter,
        "-map", "[v]",
    ]
    if audio_ok:
        cmd += ["-map", "0:a"]
    cmd += [
        "-t", str(seg_sec),
        "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
        "-pix_fmt", "yuv420p",
    ]
    if audio_ok:
        cmd += ["-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd.append(str(out_mp4))
    subprocess.run(cmd, check=True)


def build_two_hour_video(src: Path, out_mp4: Path, target_sec: int = TARGET_SECONDS) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    raw_dur = get_duration(src)
    if raw_dur < 2.5:
        raise RuntimeError(f"Klip çok kısa: {raw_dur:.2f}s")

    audio_ok = has_audio(src)

    # 1) Ateş hızını yumuşak ve doğal tempoya çek (SLOW_FACTOR=1.45 -> ~%30 daha sakin alev)
    slow_src = out_mp4.parent / "slow_source.mp4"
    atempo = max(0.5, min(1.0, 1.0 / SLOW_FACTOR))
    if audio_ok:
        cmd_slow = [
            "ffmpeg", "-y", "-i", str(src),
            "-filter_complex",
            f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,setpts={SLOW_FACTOR:.3f}*PTS,fps=24,format=yuv420p[v];"
            f"[0:a]aresample=44100,atempo={atempo:.4f}[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            str(slow_src),
        ]
    else:
        cmd_slow = [
            "ffmpeg", "-y", "-i", str(src),
            "-vf",
            f"scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,setsar=1,setpts={SLOW_FACTOR:.3f}*PTS,fps=24,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-an",
            str(slow_src),
        ]
    print(f"[FFmpeg] Ateş hızı sakinleştiriliyor ({SLOW_FACTOR:.2f}x yavaşlatma)...")
    subprocess.run(cmd_slow, check=True)

    # 2) Gerçek dikişsiz döngü: mid(xf..dur-xf) + xfade(tail->head)
    dur = get_duration(slow_src)
    master_loop = out_mp4.parent / "master_loop.mp4"
    intro_head = out_mp4.parent / "intro_head.mp4"
    outro_tail = out_mp4.parent / "outro_tail.mp4"
    intro_png = out_mp4.parent / "intro_badge.png"
    outro_png = out_mp4.parent / "outro_badge.png"

    xf = min(1.2, max(0.5, dur * 0.125))
    mid_end = dur - xf

    if audio_ok:
        fc = (
            f"[0:v]fps=24,format=yuv420p,split=3[vh][vm][vt];"
            f"[vm]trim=start={xf:.3f}:end={mid_end:.3f},setpts=PTS-STARTPTS[mid];"
            f"[vt]trim=start={mid_end:.3f}:end={dur:.3f},setpts=PTS-STARTPTS[tail];"
            f"[vh]trim=start=0.0:end={xf:.3f},setpts=PTS-STARTPTS[head];"
            f"[tail][head]xfade=transition=fade:duration={xf:.3f}:offset=0.0[tr];"
            f"[mid][tr]concat=n=2:v=1:a=0[vout];"
            f"[0:a]aresample=44100,asplit=3[ah][am][at];"
            f"[am]atrim=start={xf:.3f}:end={mid_end:.3f},asetpts=PTS-STARTPTS[amid];"
            f"[at]atrim=start={mid_end:.3f}:end={dur:.3f},asetpts=PTS-STARTPTS[atail];"
            f"[ah]atrim=start=0.0:end={xf:.3f},asetpts=PTS-STARTPTS[ahead];"
            f"[atail][ahead]acrossfade=d={xf:.3f}:c1=tri:c2=tri[atr];"
            f"[amid][atr]concat=n=2:v=0:a=1[aout]"
        )
        cmd_master = [
            "ffmpeg", "-y", "-i", str(slow_src),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            str(master_loop),
        ]
    else:
        fc = (
            f"[0:v]fps=24,format=yuv420p,split=3[vh][vm][vt];"
            f"[vm]trim=start={xf:.3f}:end={mid_end:.3f},setpts=PTS-STARTPTS[mid];"
            f"[vt]trim=start={mid_end:.3f}:end={dur:.3f},setpts=PTS-STARTPTS[tail];"
            f"[vh]trim=start=0.0:end={xf:.3f},setpts=PTS-STARTPTS[head];"
            f"[tail][head]xfade=transition=fade:duration={xf:.3f}:offset=0.0[tr];"
            f"[mid][tr]concat=n=2:v=1:a=0[vout]"
        )
        cmd_master = [
            "ffmpeg", "-y", "-i", str(slow_src),
            "-filter_complex", fc,
            "-map", "[vout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
            "-pix_fmt", "yuv420p",
            "-an",
            str(master_loop),
        ]

    print(f"[FFmpeg] Dikişsiz 24fps master döngü hazırlanıyor ({dur:.1f}s -> xfade {xf:.2f}s)...")
    subprocess.run(cmd_master, check=True)

    # 3) İlk 10s sol alt Subscribe rozeti (yumuşak açılış & kapanış)
    create_intro_badge(intro_png)
    print(f"[FFmpeg] İlk {INTRO_SECONDS}s sol alt Subscribe rozeti hazırlanıyor...")
    _render_overlay_segment(master_loop, intro_png, intro_head, INTRO_SECONDS, fade_out=True, audio_ok=audio_ok)

    # 4) Son 12s Like & Subscribe kapanış kartı
    create_outro_badge(outro_png)
    print(f"[FFmpeg] Son {OUTRO_SECONDS}s Like & Subscribe kapanış kartı hazırlanıyor...")
    _render_overlay_segment(master_loop, outro_png, outro_tail, OUTRO_SECONDS, fade_out=False, audio_ok=audio_ok)

    # 5) Gövdeyi -c copy ile çok hızlı döngüye al
    body_mp4 = out_mp4.parent / "fireplace_body.mp4"
    body_sec = max(60, target_sec - INTRO_SECONDS - OUTRO_SECONDS)
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-stream_loop", "-1",
            "-i", str(master_loop),
            "-t", str(body_sec),
            "-c", "copy",
            str(body_mp4),
        ],
        check=True,
    )

    concat_txt = out_mp4.parent / "concat.txt"
    concat_txt.write_text(
        f"file '{intro_head.resolve()}'\n"
        f"file '{body_mp4.resolve()}'\n"
        f"file '{outro_tail.resolve()}'\n",
        encoding="utf-8",
    )
    print(f"[FFmpeg] {target_sec // 3600} saatlik video birleştiriliyor (-c copy)...")
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(concat_txt),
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
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
            "embeddable": True,
            "publicStatsViewable": True,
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
