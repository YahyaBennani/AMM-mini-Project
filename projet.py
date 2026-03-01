#!/usr/bin/env python3

import os
import subprocess
import time
import threading
import requests
from http.server import HTTPServer, SimpleHTTPRequestHandler

from PIL import Image
from moviepy import VideoFileClip


MEDIA_DIR = "media"
TOKEN = "SECURE123"


# =========================
# IMAGE COMPRESSION
# =========================

def compress_image():

    input_path = input("Image input path: ")
    output_path = input("Output path: ")
    quality = int(input("Quality (1-100): "))

    start = time.time()

    img = Image.open(input_path)

    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    img.save(output_path, "JPEG", quality=quality, optimize=True)

    end = time.time()

    show_stats(input_path, output_path, end-start)


# =========================
# AUDIO COMPRESSION
# =========================

def compress_audio():

    input_file = input("Audio input path: ")
    output_file = input("Output path: ")
    bitrate = input("Bitrate (64k, 96k, 128k): ")

    start = time.time()

    subprocess.run([
        "ffmpeg",
        "-i", input_file,
        "-b:a", bitrate,
        output_file
    ])

    end = time.time()

    show_stats(input_file, output_file, end-start)


# =========================
# VIDEO COMPRESSION
# =========================

def compress_video():

    input_file = input("Video input path: ")
    codec = input("Codec (h264 / vp9): ")
    bitrate = input("Bitrate (400k / 800k / 1500k): ")

    if codec == "h264":

        output_file = "compressed_h264.mp4"

        video = VideoFileClip(input_file)

        video.write_videofile(
            output_file,
            codec="libx264",
            bitrate=bitrate,
            audio_codec="aac"
        )

    elif codec == "vp9":

        output_file = "compressed_vp9.webm"

        video = VideoFileClip(input_file)

        video.write_videofile(
            output_file,
            codec="libvpx-vp9",
            bitrate=bitrate,
            audio_codec="libopus"
        )

    show_stats(input_file, output_file, 0)


# =========================
# QoS
# =========================

def select_bitrate():

    bw = int(input("Bandwidth kbps: "))

    if bw < 500:
        return "400k"

    elif bw < 1000:
        return "800k"

    else:
        return "1500k"


# =========================
# STREAM SERVER
# =========================

class AuthHandler(SimpleHTTPRequestHandler):

    def do_GET(self):

        if f"token={TOKEN}" not in self.path:

            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"Forbidden")
            return

        return super().do_GET()


def start_server():

    port = 8000

    print(f"Streaming server started on port {port}")

    server = HTTPServer(("0.0.0.0", port), AuthHandler)

    server.serve_forever()

# =========================
# STATS
# =========================

def show_stats(original, compressed, duration):

    original_size = os.path.getsize(original)
    compressed_size = os.path.getsize(compressed)

    reduction = 100 - (compressed_size / original_size) * 100

    print("\n===== STATS =====")

    print(f"Original : {original_size/1024:.2f} KB")
    print(f"Compressed : {compressed_size/1024:.2f} KB")
    print(f"Reduction : {reduction:.2f}%")

    if duration:
        print(f"Time : {duration:.2f} sec")


# =========================
# CLI MENU
# =========================

def menu():

    while True:

        print("\n===== STREAMING CLI =====")

        print("1. Compress Image")
        print("2. Compress Audio")
        print("3. Compress Video")
        print("4. Start Streaming Server")
        print("5. Exit")

        choice = input("> ")

        if choice == "1":
            compress_image()

        elif choice == "2":
            compress_audio()

        elif choice == "3":
            compress_video()

        elif choice == "4":
            start_server()

        elif choice == "5":
            break


if __name__ == "__main__":

    menu()
