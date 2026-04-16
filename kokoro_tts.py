#!/usr/bin/env python3
"""Kokoro TTS wrapper for Jarvis - generates audio and prints the path"""
import os
import sys
import soundfile as sf
from kokoro import KPipeline

os.environ['PIP_NO_WARN_SCRIPT_LOCATION'] = '1'
os.environ['PIP_BREAK_SYSTEM_PACKAGES'] = '1'
os.environ['ESPEAKNG_LIBRARY_PATH'] = '/tmp/piper/libespeak-ng.so.1.52.0.1'
os.environ['LD_LIBRARY_PATH'] = '/tmp/piper'
sys.path.insert(0, '/home/jarvis/.local/lib/python3.12/site-packages')

voice = sys.argv[1] if len(sys.argv) > 1 else 'em_alex'
text = sys.argv[2] if len(sys.argv) > 2 else 'Hola, soy Jarvis.'

pipeline = KPipeline(lang_code='e', repo_id='hexgrad/Kokoro-82M')
generator = pipeline(text, voice=voice)

for i, (gs, ps, audio) in enumerate(generator):
    output_path = f'/tmp/jarvis_kokoro.wav'
    sf.write(output_path, audio, 24000)
    print(output_path)
    break