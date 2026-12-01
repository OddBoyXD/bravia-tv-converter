#!/usr/bin/env python3
"""
Batch Song Downloader & Sony BRAVIA TV MP3 Zipper
Strictly encodes all selected tracks to:
  - MP3 (libmp3lame)
  - 192 kbps Constant Bit Rate (CBR) — prevents Sony BRAVIA KLV-24P413D USB buffer flicker
  - 44,100 Hz (44.1 kHz) sample rate
  - 2.0 Stereo, stripped cover art (-vn)
"""

import os
import re
import json
import html
import base64
import zipfile
import urllib.parse
import urllib.request
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pyDes import des, ECB, PAD_PKCS5

SONGS = [
    {"title": "Udi Udi", "artist": "Aneesh Poojari", "vid": "YDiBYdSVDDc"},
    {"title": "Dai Dai", "artist": "Shakira & Burna Boy", "vid": "STHlKU3Cwgs"},
    {"title": "Majboor", "artist": "Sheheryar Rehan & Zoha Waseem", "vid": "pqkeu3gtBbM"},
    {"title": "Bairan", "artist": "Banjaare", "vid": "YDGTjKcedJE"},
    {"title": "Safar", "artist": "Bayaan & Sherazam", "vid": "ixMJ-vVxtLY"},
    {"title": "Waka Waka", "artist": "Shakira", "vid": "CiOU_Y8xl_U"},
    {"title": "Teri Meri Kahaani", "artist": "Arijit Singh", "vid": "fPa6WCYdxi0"},
    {"title": "Life Goes On", "artist": "Oliver Tree", "vid": "hhAAXsxJa7I"},
    {"title": "Pal Pal", "artist": "Talwiinder", "vid": "ABjAcftEr04"},
    {"title": "Sahiba", "artist": "Aditya Rikhari", "vid": "MqAOZIebR6c"},
    {"title": "Champions", "artist": "IShowSpeed", "vid": "b4GlO9eX1zg"},
    {"title": "Humnava Mere", "artist": "Jubin Nautiyal", "vid": "TCvx7h960Yk"},
    {"title": "Kalyani", "artist": "ARJN & Shreya Ghoshal", "vid": "1U68qiA-2OQ"},
    {"title": "Ye Tune Kya Kiya", "artist": "Javed Bashir", "vid": "664cxQFE5tk"},
    {"title": "Shape of You", "artist": "Ed Sheeran", "vid": "lwlJpdXjJvk"},
    {"title": "Samjho Na", "artist": "Aditya Rikhari", "vid": "sKo7CqE2qxI"},
    {"title": "Paro", "artist": "Aditya Rikhari & UNPLG'd", "vid": "MfG1ja-qwng"},
    {"title": "Jugraafiya", "artist": "Udit Narayan & Shreya Ghoshal", "vid": "_puM6nerpwA"},
    {"title": "Barsaat", "artist": "Banjaare", "vid": "FnivetkE1X8"},
    {"title": "Sapphire", "artist": "Ed Sheeran & Arijit Singh", "vid": "7ic9upUl9wU"},
    {"title": "Haseen", "artist": "Talwiinder", "vid": "1wqJ3e0k5ZM"},
    {"title": "Boom Shaka", "artist": "KR$NA & Dhanda Nyoliwala", "vid": "XXLbHtyrry0"},
    {"title": "Hips Don't Lie", "artist": "Shakira & Wyclef Jean", "vid": "pYO89iluGj0"},
    {"title": "Naal Nachna", "artist": "Shashwat Sachdev & Afsana Khan", "vid": "Z0HYO1YeNMk"},
    {"title": "Lutt Le Gaya", "artist": "Shashwat Sachdev & Simran Choudhary", "vid": "ZxLty8sXTTg"},
    {"title": "Saiyaara", "artist": "Faheem Abdullah", "vid": "jKBW0ZMOaDw"},
    {"title": "Tu Hai Kahan", "artist": "AUR", "vid": "yuBE5Ic1GuQ"},
    {"title": "Jo Tum Mere Ho", "artist": "Anuv Jain", "vid": "9nTaM-XTdA0"},
    {"title": "Dracula (JENNIE Remix)", "artist": "Tame Impala & JENNIE", "vid": "9GfpUQOAwjI"},
    {"title": "Tere Bina", "artist": "A.R. Rahman", "vid": "1g-w7_nrYis"},
    {"title": "Sitaare", "artist": "Arijit Singh", "vid": "y04q4YuZzwY"},
    {"title": "Ordinary", "artist": "Alex Warren", "vid": "vjD_L2QikmQ", "sid": "T0nmzX0m"},
    {"title": "Husn", "artist": "Anuv Jain", "vid": "ZMnpowM0Kz4"},
    {"title": "Udi Udi", "artist": "Aneesh & Sarkar", "vid": "RcoxoIk-eMQ"},
    {"title": "Die With A Smile", "artist": "Lady Gaga & Bruno Mars", "vid": "_Ht7ApEJ--s", "sid": "VaNhRJHr"},
    {"title": "Tere Liye", "artist": "Atif Aslam & Shreya Ghoshal", "vid": "3qyqrMzLZGk", "sc_q": "Tere Liye Atif Aslam Shreya Ghoshal Prince"},
    {"title": "Safar (Slowed + Reverb)", "artist": "Bayaan & Sherazam", "vid": "q20UBg3kj04"},
    {"title": "Perfect", "artist": "Ed Sheeran", "vid": "rrENEmTNSd4"},
    {"title": "Aaj Se Teri", "artist": "Arijit Singh", "vid": "eqTkGUU-yhI"},
    {"title": "Luther", "artist": "Kendrick Lamar & SZA", "vid": "AJmM91IW0Hw"},
    {"title": "Sajni", "artist": "Arijit Singh", "vid": "p71ytgJ_63c"},
    {"title": "Tu Hi Disda", "artist": "Arijit Singh & Nikhita Gandhi", "vid": "odhbNTbo-g0"},
    {"title": "Aavan Jaavan", "artist": "Pritam & Arijit Singh", "vid": "X4wZtKPpz8M"},
    {"title": "Pardesiya", "artist": "Sonu Nigam & Krishnakali Saha", "vid": "48-gFOiHd2Q"},
    {"title": "Arz Kiya Hai", "artist": "Anuv Jain", "vid": "wjXcUdKmCaI"},
    {"title": "Dekhha Tenu", "artist": "Mohammad Faiz", "vid": "BzVObiTFW1g"},
    {"title": "Ve Haaniyaan", "artist": "Danny & Avvy Sra", "vid": "rb9dD7ofU-E"},
    {"title": "Tainu Khabar Nahi", "artist": "Arijit Singh & Sachin-Jigar", "vid": "3gYt877hii4"},
    {"title": "Pehle Bhi Main", "artist": "Vishal Mishra", "vid": "D1Un4_5bI4s"},
    {"title": "Soulmate", "artist": "Badshah & Arijit Singh", "vid": "TWxQrwkqwmI"},
    {"title": "Akhiyaan Gulaab", "artist": "Mitraz", "vid": "Wcn0jIyGJ04"},
    {"title": "Dilruba Dilnasheen", "artist": "Rito Riba & Siddhant Kaushal", "vid": "0Br9gR-5XGE"},
    {"title": "Jai Jai Ram", "artist": "A.R. Rahman & Shreya Ghoshal", "vid": "jXfdWl1BsZI"},
]

BANNED = [
    "karaoke", "instrumental", "all keys", "tribute", "cover",
    "8-bit", "8 bit", "16-bit", "16 bit", "emulation", "lullaby",
    "ringtone", "piano version", "guitar version", "music box",
    "backing track", "parody"
]

def is_match(target_title: str, cand_title: str, target_artist: str, cand_meta: str) -> bool:
    t_low = html.unescape(target_title).lower()
    c_low = html.unescape(cand_title).lower()
    m_low = html.unescape(cand_meta).lower()
    for kw in BANNED:
        if kw not in t_low and (kw in c_low or kw in m_low):
            return False
    if "remix" not in t_low and ("remix" in c_low or "lofi" in c_low or "slowed" in c_low):
        return False

    def words(s):
        c = re.sub(r'\(.*?\)|\[.*?\]', '', html.unescape(s))
        c = re.sub(r'[^a-zA-Z0-9 ]', ' ', c).lower()
        return {w for w in c.split() if w not in {"the", "a", "an", "from", "single", "ep", "version"}}

    tw = words(target_title)
    cw = words(cand_title)
    if not tw or not cw:
        return False
    overlap = tw.intersection(cw)
    if not (len(overlap) / len(tw) >= 0.5 or len(overlap) >= min(2, len(tw))):
        return False

    stop = {"the", "and", "feat", "with", "for", "you"}
    aw = {w for w in re.sub(r'[^a-zA-Z0-9 ]', ' ', target_artist.lower()).split() if len(w) >= 3 and w not in stop}
    if aw and m_low and not any(w in m_low for w in aw):
        return False
    return True

def encode_bravia_mp3(input_path: str, output_mp3: str) -> bool:
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-vn", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        output_mp3
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return res.returncode == 0 and os.path.exists(output_mp3) and os.path.getsize(output_mp3) > 100000

def try_jiosaavn_by_id(sid: str, raw_out: str) -> bool:
    try:
        det_url = f"https://www.jiosaavn.com/api.php?__call=song.getDetails&cc=in&_format=json&pids={sid}"
        det = json.loads(urllib.request.urlopen(urllib.request.Request(det_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10).read().decode("utf-8"))
        enc_url = det.get(sid, {}).get("encrypted_media_url")
        if not enc_url:
            return False
        cipher = des(b"38346591", ECB, b"\0\0\0\0\0\0\0\0", pad=None, padmode=PAD_PKCS5)
        direct = cipher.decrypt(base64.b64decode(enc_url.strip()), padmode=PAD_PKCS5).decode("utf-8").replace("_96.mp4", "_320.mp4")
        urllib.request.urlretrieve(direct, raw_out)
        return os.path.exists(raw_out) and os.path.getsize(raw_out) > 100000
    except Exception:
        return False

def try_jiosaavn(title: str, artist: str, raw_out: str, sid: str = None) -> bool:
    if sid and try_jiosaavn_by_id(sid, raw_out):
        return True
    for q in [f"{title} {artist}", title]:
        try:
            url = f"https://www.jiosaavn.com/api.php?__call=autocomplete.get&query={urllib.parse.quote(q)}&_format=json&_marker=0&cc=in"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
            cands = data.get("topquery", {}).get("data", []) + data.get("songs", {}).get("data", [])
            matched = None
            for s in cands:
                more = s.get("more_info") or {}
                meta = f"{s.get('description', '')} {more.get('primary_artists', '')} {more.get('singers', '')}"
                if is_match(title, s.get("title", ""), artist, meta):
                    matched = s
                    break
            if not matched:
                continue
            sid = matched["id"]
            det_url = f"https://www.jiosaavn.com/api.php?__call=song.getDetails&cc=in&_format=json&pids={sid}"
            det = json.loads(urllib.request.urlopen(urllib.request.Request(det_url, headers={"User-Agent": "Mozilla/5.0"}), timeout=10).read().decode("utf-8"))
            enc_url = det.get(sid, {}).get("encrypted_media_url")
            if not enc_url:
                continue
            cipher = des(b"38346591", ECB, b"\0\0\0\0\0\0\0\0", pad=None, padmode=PAD_PKCS5)
            direct = cipher.decrypt(base64.b64decode(enc_url.strip()), padmode=PAD_PKCS5).decode("utf-8").replace("_96.mp4", "_320.mp4")
            urllib.request.urlretrieve(direct, raw_out)
            if os.path.exists(raw_out) and os.path.getsize(raw_out) > 100000:
                return True
        except Exception:
            pass
    return False

def try_soundcloud(title: str, artist: str, raw_out: str, custom_q: str = None) -> bool:
    base = raw_out + ".sc"
    reject_rx = r"(?i)(karaoke|instrumental|8-bit|16-bit|cover|tribute|remix|lofi|slowed|reverb|sped up|nightcore|teaser|preview)"
    if "remix" in title.lower() or "slowed" in title.lower():
        reject_rx = r"(?i)(karaoke|8-bit|16-bit|tribute|teaser)"
    q = custom_q or f"{title} {artist}"
    cmd = [
        "yt-dlp", "-f", "ba/b", "--match-filter", "duration > 60 & duration < 600",
        "--reject-title", reject_rx, "--max-downloads", "1",
        "-o", base + ".%(ext)s", "--no-playlist", "--no-warnings",
        f"scsearch5:{q}"
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
    for fn in os.listdir(os.path.dirname(raw_out)):
        full = os.path.join(os.path.dirname(raw_out), fn)
        if full.startswith(base) and os.path.getsize(full) > 100000:
            os.replace(full, raw_out)
            return True
    return False

def try_youtube_id(vid: str, raw_out: str) -> bool:
    base = raw_out + ".yt"
    cmd = [
        "yt-dlp", "-f", "ba/b", "-o", base + ".%(ext)s", "--no-playlist", "--no-warnings",
        f"https://www.youtube.com/watch?v={vid}"
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45)
    for fn in os.listdir(os.path.dirname(raw_out)):
        full = os.path.join(os.path.dirname(raw_out), fn)
        if full.startswith(base) and os.path.getsize(full) > 100000:
            os.replace(full, raw_out)
            return True
    return False

def process_song(idx: int, song: dict, out_dir: str):
    title, artist, vid = song["title"], song["artist"], song["vid"]
    safe_name = re.sub(r'[\\/*?:"<>|]', '', f"{title} - {artist}").strip()
    out_mp3 = os.path.join(out_dir, f"{safe_name}.mp3")
    if os.path.exists(out_mp3):
        out_mp3 = os.path.join(out_dir, f"{safe_name} ({idx}).mp3")
    raw_out = os.path.join(out_dir, f"_raw_{idx}.tmp")

    src = None
    if try_jiosaavn(title, artist, raw_out, song.get("sid")):
        src = "JioSaavn 320k"
    elif try_soundcloud(title, artist, raw_out, song.get("sc_q")):
        src = "SoundCloud"
    elif try_youtube_id(vid, raw_out):
        src = "YouTube Channel"

    if src and encode_bravia_mp3(raw_out, out_mp3):
        if os.path.exists(raw_out):
            os.remove(raw_out)
        size_mb = os.path.getsize(out_mp3) / (1024 * 1024)
        print(f"[OK {idx:02d}/53] ({src}) -> {os.path.basename(out_mp3)} ({size_mb:.1f} MB)")
        return out_mp3
    if os.path.exists(raw_out):
        os.remove(raw_out)
    print(f"[FAIL {idx:02d}/53] {title} - {artist}")
    return None

def main():
    out_dir = "bravia_songs_mp3"
    os.makedirs(out_dir, exist_ok=True)
    ok_files = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(process_song, i + 1, s, out_dir): s for i, s in enumerate(SONGS)}
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                ok_files.append(res)

    zip_path = "Sony_Bravia_53_Songs_192kbps.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(ok_files):
            zf.write(f, arcname=os.path.basename(f))

    zip_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"\n=== DONE: {len(ok_files)}/{len(SONGS)} songs packed into {zip_path} ({zip_mb:.1f} MB) ===")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a") as gf:
            gf.write(f"zip_file={zip_path}\n")
            gf.write(f"song_count={len(ok_files)}\n")
            gf.write(f"zip_size_mb={zip_mb:.1f}\n")

if __name__ == "__main__":
    main()
