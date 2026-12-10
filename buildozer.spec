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
android.api = 34
android.minapi = 24
android.build_tools_version = 34.0.0
android.ndk = 25b
android.accept_sdk_license = True
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 0
