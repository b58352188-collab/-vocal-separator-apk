[app]
title = Vocal Separator
package.name = vocalseparator
package.domain = org.myapps
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,html,css,js
version = 1.0
requirements = python3,flask,torch,torchaudio,demucs,ffmpeg,numpy,scipy,einops,julius,lameenc,safetensors
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_AUDIO
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 0
