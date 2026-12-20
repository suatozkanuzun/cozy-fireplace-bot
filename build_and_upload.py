import os
import subprocess
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

TARGET_SECONDS = 7200  # 2 saat
INTRO_SECONDS = 10     # İlk 10 saniyede sol alt köşede zarif Subscribe rozeti
OUTRO_SECONDS = 12     # Son 12 saniyede Like & Subscribe kapanış kartı
SHORT_SECONDS = 12     # Otomatik dikey Shorts süresi
SLOW_FACTOR = 1.45     # Ateş hızını ~%30 yavaşlatır (1.0 = normal, 1.45 = sakin ve doğal)
VIDEO_EXTS = (".mp4", ".mov", ".mkv", ".webm")

# (keywords, long_title, hook_desc, tags, hashtags, short_title, short_line1, short_line2)
SEO_PRESETS = [
    (
        ("snow", "winter", "blizzard", "kar"),
        "❄️ Cozy Snowy Cabin Fireplace (2 HOURS) | Crackling Fire Sounds for Sleep & Study",
        "Escape the freezing winter storm outside. Curl up beside this warm glowing stone fireplace while soft snow falls in the quiet night. Pure crackling wood fire sounds—no music, no talking—ideal for deep sleep, studying, reading, or turning your TV into a relaxing winter retreat.",
        ["snowy cabin fireplace", "winter fireplace", "cozy fireplace", "fireplace sounds for sleep", "crackling fire sounds", "snowstorm ambience", "winter ambience", "no music fireplace", "study ambience", "relaxing fireplace", "2 hour fireplace", "fireplace tv background", "warm hearth", "wood fire crackling", "asmr fire"],
        "#fireplace #winterfireplace #cozyambience #sleepsounds #cracklingfire",
        "Cozy Snowy Cabin Fireplace 🔥 Full 2-Hour Video Below! #shorts #fireplace",
        "POV: It's snowing outside",
        "& the fire is crackling",
    ),
    (
        ("rain", "storm", "yagmur", "thunder"),
        "🌧️ Cozy Fireplace & Rain Sounds (2 HOURS) | Crackling Fire for Deep Sleep & Focus",
        "Listen to the calming blend of gentle rain tapping on the window and a warm crackling wood fireplace. No music, no sudden loud noises—crafted to help you fall asleep faster, focus while studying or working, and calm a busy mind.",
        ["fireplace and rain", "rain and fireplace sounds", "cozy fireplace", "sleep sounds", "crackling fire", "rain sounds for sleeping", "study ambience", "focus ambience", "no music fireplace", "storm ambience", "relaxing fire", "2 hour fireplace", "night ambience", "asmr rain fire", "cabin rain"],
        "#fireplace #rainandfireplace #sleepsounds #studyambience #relaxing",
        "Rain & Cozy Fireplace Sounds 🌧️🔥 Full 2-Hour Video Below! #shorts #fireplace",
        "Close your eyes and listen",
        "to rain & crackling fire",
    ),
    (
        ("library", "book", "study", "office", "kutuphane"),
        "📚 Cozy Old Library Fireplace (2 HOURS) | Warm Crackling Fire for Studying & Reading",
        "Step into a quiet wooden library lit only by golden embers and warm candlelight. This 2-hour crackling fireplace ambience creates the perfect distraction-free atmosphere for deep studying, reading, writing, or late-night focus.",
        ["library fireplace", "study fireplace", "dark academia ambience", "cozy fireplace", "reading ambience", "crackling fire sounds", "no music fireplace", "focus background", "study with me ambience", "warm fireplace", "2 hour fireplace", "relaxing fire", "bookshop ambience", "asmr crackling fire", "quiet study room"],
        "#studyambience #libraryfireplace #darkacademia #reading #cozyfireplace",
        "Old Library Fireplace 📚🔥 Full 2-Hour Video Below! #shorts #studyambience",
        "Your quiet night library",
        "just opened for you",
    ),
    (
        ("camp", "forest", "woods", "orman", "kamp"),
        "🌲 Night Campfire in the Forest (2 HOURS) | Crackling Wood Fire Sounds for Sleep",
        "Unwind beneath the stars beside a glowing campfire deep in the quiet forest. Pure natural crackling wood and soft night ambience with no music—perfect for stress relief, meditation, deep sleep, and calm evenings.",
        ["campfire sounds", "forest campfire", "night campfire", "crackling campfire", "sleep sounds", "nature sounds for sleeping", "no music campfire", "wood fire sounds", "camping ambience", "relaxing fire", "2 hour campfire", "outdoor fire", "asmr campfire", "deep sleep ambience", "forest night"],
        "#campfire #forestambience #sleepsounds #cracklingfire #relaxing",
        "Forest Night Campfire 🌲🔥 Full 2-Hour Video Below! #shorts #campfire",
        "Under the quiet forest sky",
        "by a crackling campfire",
    ),
    (
        ("christmas", "holiday", "noel", "yilbasi"),
        "🎄 Cozy Christmas Fireplace (2 HOURS) | Warm Crackling Fire & Holiday Ambience",
        "Bring warm holiday magic to your living room. Soft twinkling lights, glowing embers, and natural crackling firewood—no music, no interruptions—ideal for family dinners, TV background, reading, or peaceful holiday nights.",
        ["christmas fireplace", "holiday fireplace", "cozy christmas ambience", "crackling fire sounds", "fireplace tv background", "no music fireplace", "winter holiday ambience", "warm fireplace", "2 hour fireplace", "relaxing christmas", "cozy living room", "wood fire crackling", "festive ambience", "sleep sounds", "christmas eve"],
        "#christmasfireplace #cozychristmas #fireplace #holidayambience #cracklingfire",
        "Cozy Christmas Fireplace 🎄🔥 Full 2-Hour Video Below! #shorts #fireplace",
        "Warm Christmas Eve glow",
        "& crackling firewood",
    ),
    (
        ("castle", "tavern", "medieval", "sato"),
        "🏰 Medieval Stone Castle Fireplace (2 HOURS) | Crackling Hearth Sounds for Reading & Sleep",
        "Step inside a quiet medieval stone hall beside a massive arched hearth fireplace. Deep warm embers and natural crackling firewood echoing softly—no music, no talking—ideal for reading, fantasy writing, deep focus, or peaceful sleep.",
        ["medieval fireplace", "castle fireplace", "tavern ambience", "stone hearth fireplace", "cozy fireplace", "crackling fire sounds", "no music fireplace", "reading ambience", "sleep sounds", "fantasy ambience", "2 hour fireplace", "relaxing fireplace", "fireplace tv background", "wood fire crackling", "asmr fire"],
        "#medievalfireplace #castleambience #cozyfireplace #cracklingfire #sleepsounds",
        "Medieval Castle Fireplace 🏰🔥 Full 2-Hour Video Below! #shorts #fireplace",
        "A quiet medieval stone hall",
        "for deep reading & sleep",
    ),
]

DEFAULT_PRESET = (
    "🔥 Cozy Stone Fireplace (2 HOURS) | Crackling Fire Sounds for Sleep & Relaxation",
    "Slow down and enjoy the warmth of a glowing stone hearth fireplace with crisp, natural crackling firewood sounds. No music, no talking—made for deep sleep, studying, reading, meditation, or running smoothly as a cozy TV background.",
    ["cozy fireplace", "fireplace sounds", "crackling fire sounds", "fireplace for sleep", "no music fireplace", "relaxing fireplace", "2 hour fireplace", "study ambience", "fireplace tv background", "wood fire crackling", "warm hearth", "sleep sounds", "stress relief", "asmr fireplace", "calm ambience"],
    "#fireplace #cozyfireplace #cracklingfire #sleepsounds #relaxing",
    "Cozy Stone Fireplace 🔥 Full 2-Hour Video Below! #shorts #fireplace",
    "Put this crackling fire",
    "on your TV tonight",
)


def build_seo_pack(clip: Path) -> dict:
    name_low = clip.stem.lower()
    matched = None
    for row in SEO_PRESETS:
        if any(k in name_low for k in row[0]):
            matched = row[1:]
            break
    if matched is None:
        matched = DEFAULT_PRESET

    title, hook_desc, tags, hashtags, short_title, short_line1, short_line2 = matched
    long_desc = (
        f"{hook_desc}\n\n"
        "Best for:\n"
        "• Deep sleep & insomnia relief\n"
        "• Studying, reading & deep work\n"
        "• Cozy living room TV background\n\n"
        "Enjoying the warmth? Hit Like and Subscribe to Ember Nights for new cozy fireplaces every week.\n\n"
        "Note: Ambient visuals created with AI-assisted tools.\n\n"
        f"{hashtags}"
    )
    short_desc = (
        "Pure crackling wood fire sounds—no music, no talking. "
        "Tap the related video below for the full 2-hour fireplace ambience for sleep, reading & study!\n\n"
        f"{hashtags} #shorts"
    )
    short_tags = list(dict.fromkeys(["fireplace shorts", "shorts"] + tags[:13]))
    return {
        "title": title,
        "description": long_desc,
        "tags": tags,
        "short_title": short_title,
        "short_description": short_desc,
        "short_tags": short_tags,
        "short_line1": short_line1,
        "short_line2": short_line2,
    }


def _load_font(path: str, size: int):
    if os.path.exists(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def create_intro_badge(out_png: Path) -> None:
    """Sol alt köşede küçük, zarif, rahatsız etmeyen ilk 10 saniye rozeti."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_main = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    font_sub = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    x1, y1 = 68, h - 168
    x2, y2 = x1 + 560, y1 + 96

    draw.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=(18, 12, 8, 185), outline=(235, 175, 85, 210), width=2)
    draw.rounded_rectangle([x1 + 14, y1 + 18, x1 + 20, y2 - 18], radius=3, fill=(245, 180, 75, 240))
    draw.text((x1 + 36, y1 + 18), "EMBER NIGHTS", font=font_main, fill=(255, 224, 170, 245))
    draw.text((x1 + 36, y1 + 54), "Subscribe for weekly cozy fireplaces  •  No music", font=font_sub, fill=(235, 225, 210, 220))
    img.save(out_png)


def create_outro_badge(out_png: Path) -> None:
    """Son 12 saniyede ortada zarif Like & Subscribe kapanış kartı."""
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_main = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
    font_sub = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    box_w, box_h = 820, 150
    x1 = (w - box_w) // 2
    y1 = h - 220
    x2, y2 = x1 + box_w, y1 + box_h

    draw.rounded_rectangle([x1, y1, x2, y2], radius=26, fill=(18, 12, 8, 210), outline=(235, 175, 85, 235), width=3)
    line1 = "LIKE  •  SUBSCRIBE"
    line2 = "EMBER NIGHTS  —  NEW FIREPLACES EVERY WEEK"
    b1 = draw.textbbox((0, 0), line1, font=font_main)
    b2 = draw.textbbox((0, 0), line2, font=font_sub)
    draw.text(((w - (b1[2] - b1[0])) // 2, y1 + 32), line1, font=font_main, fill=(255, 222, 165, 255))
    draw.text(((w - (b2[2] - b2[0])) // 2, y1 + 92), line2, font=font_sub, fill=(235, 225, 210, 230))
    img.save(out_png)


def create_thumbnail(slow_src: Path, thumb_out: Path) -> None:
    """1280x720 kontrastlı, sol üstte 2 HOURS / NO MUSIC • HD rozetli kapak üretir."""
    dur = get_duration(slow_src)
    raw_png = thumb_out.parent / "thumb_raw.png"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{dur * 0.5:.2f}", "-i", str(slow_src), "-frames:v", "1", str(raw_png)],
        check=True,
    )
    img = Image.open(raw_png).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(1.14)
    img = ImageEnhance.Sharpness(img).enhance(1.08)
    base = img.convert("RGBA")

    overlay = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    f_big = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    f_sm = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)

    x1, y1 = 42, 40
    x2, y2 = 342, 154
    d.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=(18, 12, 8, 212), outline=(240, 180, 82, 235), width=3)
    d.rounded_rectangle([x1 + 14, y1 + 20, x1 + 20, y2 - 20], radius=3, fill=(245, 180, 75, 245))
    d.text((x1 + 38, y1 + 20), "2 HOURS", font=f_big, fill=(255, 238, 205, 255))
    d.text((x1 + 40, y1 + 74), "NO MUSIC  •  HD", font=f_sm, fill=(242, 188, 92, 245))

    Image.alpha_composite(base, overlay).convert("RGB").save(thumb_out, quality=94, optimize=True)
    print(f"[Thumbnail] Hazır: {thumb_out} ({thumb_out.stat().st_size // 1024} KB)")


def build_short_video(slow_src: Path, short_out: Path, line1: str, line2: str, audio_ok: bool) -> None:
    """12 saniyelik 1080x1920 dikey Shorts üretir (üst-orta güvenli yazı alanlı)."""
    ov_png = short_out.parent / "short_ov.png"
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f_s1 = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 48)
    f_s2 = _load_font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)

    def draw_center(y: int, text: str, font, fill):
        bb = d.textbbox((0, 0), text, font=font)
        x = (1080 - (bb[2] - bb[0])) // 2
        d.text((x + 3, y + 3), text, font=font, fill=(0, 0, 0, 180))
        d.text((x, y), text, font=font, fill=fill)

    d.rounded_rectangle([96, 255, 984, 470], radius=28, fill=(14, 10, 7, 140), outline=(235, 175, 85, 155), width=2)
    draw_center(288, line1, f_s1, (255, 244, 224, 255))
    draw_center(352, line2, f_s1, (255, 214, 148, 255))
    draw_center(420, "Full 2-hour video linked below", f_s2, (235, 225, 210, 235))
    img.save(ov_png)

    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", str(slow_src),
        "-loop", "1", "-i", str(ov_png),
        "-filter_complex",
        "[0:v]crop=608:1080:(iw-608)/2:0,scale=1080:1920,setsar=1,fps=24,format=yuv420p[bg];"
        "[1:v]format=rgba[ov];"
        "[bg][ov]overlay=0:0[v]",
        "-map", "[v]",
    ]
    if audio_ok:
        cmd += ["-map", "0:a"]
    cmd += [
        "-t", str(SHORT_SECONDS),
        "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
    ]
    if audio_ok:
        cmd += ["-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]
    else:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", str(short_out)]
    print(f"[FFmpeg] Otomatik {SHORT_SECONDS}s dikey Shorts hazırlanıyor...")
    subprocess.run(cmd, check=True)
    print(f"[Shorts] Hazır: {short_out} ({short_out.stat().st_size / (1024 * 1024):.1f} MB)")


def get_duration(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def has_audio(path: Path) -> bool:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)],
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


def prepare_slow_source(src: Path, slow_src: Path, audio_ok: bool) -> None:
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


def build_two_hour_video(slow_src: Path, out_mp4: Path, audio_ok: bool, target_sec: int = TARGET_SECONDS) -> None:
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

    create_intro_badge(intro_png)
    print(f"[FFmpeg] İlk {INTRO_SECONDS}s sol alt Subscribe rozeti hazırlanıyor...")
    _render_overlay_segment(master_loop, intro_png, intro_head, INTRO_SECONDS, fade_out=True, audio_ok=audio_ok)

    create_outro_badge(outro_png)
    print(f"[FFmpeg] Son {OUTRO_SECONDS}s Like & Subscribe kapanış kartı hazırlanıyor...")
    _render_overlay_segment(master_loop, outro_png, outro_tail, OUTRO_SECONDS, fade_out=False, audio_ok=audio_ok)

    body_mp4 = out_mp4.parent / "fireplace_body.mp4"
    body_sec = max(60, target_sec - INTRO_SECONDS - OUTRO_SECONDS)
    subprocess.run(
        ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(master_loop), "-t", str(body_sec), "-c", "copy", str(body_mp4)],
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
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", "-movflags", "+faststart", str(out_mp4)],
        check=True,
    )
    print(f"[FFmpeg] Hazır: {out_mp4} ({out_mp4.stat().st_size / (1024 * 1024):.1f} MB)")


def get_youtube_client():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"].strip(),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"].strip(),
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"].strip(),
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    return build("youtube", "v3", credentials=creds)


def upload_video(yt, video_path: Path, title: str, description: str, tags: list[str], label: str) -> str:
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
            print(f"[YouTube {label}] Yükleme: %{int(status.progress() * 100)}")
    return resp["id"]


def upload_thumbnail(yt, video_id: str, thumb_path: Path) -> None:
    try:
        media = MediaFileUpload(str(thumb_path), mimetype="image/jpeg", resumable=False)
        yt.thumbnails().set(videoId=video_id, media_body=media).execute()
        print(f"[YouTube] Özel thumbnail yüklendi ({video_id})")
    except Exception as exc:
        print(f"[Uyarı] Thumbnail otomatik eklenemedi (manuel ekleyebilirsin): {exc}")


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

    out_dir = Path("output")
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dur = get_duration(src)
    if raw_dur < 2.5:
        raise RuntimeError(f"Klip çok kısa: {raw_dur:.2f}s")
    audio_ok = has_audio(src)

    slow_src = out_dir / "slow_source.mp4"
    prepare_slow_source(src, slow_src, audio_ok)

    seo = build_seo_pack(src)
    print(f"[SEO] Başlık: {seo['title']}")

    # 1) 2 saatlik ana video
    out_mp4 = out_dir / "fireplace_2h.mp4"
    build_two_hour_video(slow_src, out_mp4, audio_ok, target_sec=TARGET_SECONDS)

    # 2) Otomatik özel thumbnail (1280x720)
    thumb_jpg = out_dir / "thumbnail.jpg"
    create_thumbnail(slow_src, thumb_jpg)

    # 3) Otomatik 12s dikey Shorts (9:16)
    short_mp4 = out_dir / "fireplace_short.mp4"
    build_short_video(slow_src, short_mp4, seo["short_line1"], seo["short_line2"], audio_ok)

    yt = get_youtube_client()

    # Ana videoyu ve kapağını yükle
    long_id = upload_video(yt, out_mp4, seo["title"], seo["description"], seo["tags"], "LONG")
    print("Uploaded Fireplace Video ID:", long_id)
    upload_thumbnail(yt, long_id, thumb_jpg)

    # Shorts köprüsünü yükle (ana video başarısız olmadan ayrı try/except)
    try:
        short_id = upload_video(yt, short_mp4, seo["short_title"], seo["short_description"], seo["short_tags"], "SHORTS")
        print("Uploaded Fireplace Short ID:", short_id)
    except Exception as exc:
        print(f"[Uyarı] Shorts otomatik yüklenemedi: {exc}")

    Path("used_flow_clips.txt").write_text(src.as_posix() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
