#!/usr/bin/env python3
"""
Batch Lyrical Video Downloader & Sony BRAVIA TV MP4 Zipper
Downloads all 53 selected YouTube lyrical videos and transcodes them strictly for
Sony BRAVIA KLV-24P413D USB playback:
  - Container: .mp4 (+faststart)
  - Video: H.264 Main Profile Level 3.1, max 1280x720, yuv420p, CRF 23
  - Audio: AAC-LC Stereo 192 kbps @ 44,100 Hz (Zero-Flicker Invariant)
"""

import os
import re
import zipfile
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed

VIDEOS = [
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
    {"title": "Ordinary", "artist": "Alex Warren", "vid": "vjD_L2QikmQ"},
    {"title": "Husn", "artist": "Anuv Jain", "vid": "ZMnpowM0Kz4"},
    {"title": "Udi Udi", "artist": "Aneesh & Sarkar", "vid": "RcoxoIk-eMQ"},
    {"title": "Die With A Smile", "artist": "Lady Gaga & Bruno Mars", "vid": "_Ht7ApEJ--s"},
    {"title": "Tere Liye", "artist": "Atif Aslam & Shreya Ghoshal", "vid": "3qyqrMzLZGk"},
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

def download_yt_video(vid: str, raw_path: str) -> bool:
    url = f"https://www.youtube.com/watch?v={vid}"
    base = raw_path + ".yt"
    cmd = [
        "yt-dlp",
        "-f", "bv[height<=720]+ba/b[height<=720]/b",
        "--merge-output-format", "mp4",
        "-o", base + ".%(ext)s",
        "--no-playlist",
        "--no-warnings",
    ]
    if os.path.exists("cookies.txt") and os.path.getsize("cookies.txt") > 10:
        cmd.extend(["--cookies", "cookies.txt"])
    cmd.append(url)
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120)
    for fn in os.listdir(os.path.dirname(raw_path)):
        full = os.path.join(os.path.dirname(raw_path), fn)
        if full.startswith(base) and os.path.getsize(full) > 200000:
            os.replace(full, raw_path)
            return True
    print(f"  [yt-dlp error {vid}]: {res.stdout[-300:]}")
    return False

def transcode_bravia_mp4(raw_path: str, out_mp4: str) -> bool:
    cmd = [
        "ffmpeg", "-y", "-threads", "2", "-i", raw_path,
        "-vf", "scale='min(1280,iw)':-2:flags=lanczos",
        "-c:v", "libx264", "-profile:v", "main", "-level", "3.1",
        "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "23",
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "44100",
        "-movflags", "+faststart",
        out_mp4
    ]
    res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
    return res.returncode == 0 and os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 200000

def process_video(idx: int, item: dict, out_dir: str):
    title, artist, vid = item["title"], item["artist"], item["vid"]
    safe_name = re.sub(r'[\\/*?:"<>|]', '', f"{title} - {artist}").strip()
    out_mp4 = os.path.join(out_dir, f"{safe_name}.mp4")
    if os.path.exists(out_mp4):
        out_mp4 = os.path.join(out_dir, f"{safe_name} ({idx}).mp4")
    raw_path = os.path.join(out_dir, f"_raw_{idx}.mp4")

    if download_yt_video(vid, raw_path) and transcode_bravia_mp4(raw_path, out_mp4):
        if os.path.exists(raw_path):
            os.remove(raw_path)
        mb = os.path.getsize(out_mp4) / (1024 * 1024)
        print(f"[OK {idx:02d}/53] {os.path.basename(out_mp4)} ({mb:.1f} MB)")
        return out_mp4

    if os.path.exists(raw_path):
        os.remove(raw_path)
    print(f"[FAIL {idx:02d}/53] {title} - {artist} ({vid})")
    return None

def main():
    out_dir = "bravia_videos_mp4"
    os.makedirs(out_dir, exist_ok=True)
    ok_files = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(process_video, i + 1, v, out_dir): v for i, v in enumerate(VIDEOS)}
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                ok_files.append(res)

    zip_path = "Sony_Bravia_53_Lyrical_Videos_720p_MP4.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as zf:
        for f in sorted(ok_files):
            zf.write(f, arcname=os.path.basename(f))

    zip_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"\n=== DONE: {len(ok_files)}/{len(VIDEOS)} videos packed into {zip_path} ({zip_mb:.1f} MB) ===")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a") as gf:
            gf.write(f"zip_file={zip_path}\n")
            gf.write(f"video_count={len(ok_files)}\n")
            gf.write(f"zip_size_mb={zip_mb:.1f}\n")

if __name__ == "__main__":
    main()
