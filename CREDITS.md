# Credits

This kit stands on other people's work. Built by Chen Lehner on top of:

- **Nate Herk's Herk Edit Kit** (https://github.com/nateherkai/herk-edit-kit). The foundation. Its transcript-driven cutting, mistake review, short-form workflow, motion-graphics cards and verification habits are what this layer sits on, and its idea of turning every note into a rule shaped how `EDITING-RULES.md` is written. Install it from Nate's GitHub and read his `LICENSE`, `THIRD_PARTY_NOTICES.md` and editing playbook.
- **HyperFrames** by HeyGen (https://github.com/heygen-com/hyperframes, Apache-2.0), the HTML-to-video renderer inside the Herk kit.
- **whisper.cpp** by ggml-org (https://github.com/ggml-org/whisper.cpp, MIT), which makes free local transcription possible, and OpenAI's Whisper models it runs.
- **FFmpeg** (https://ffmpeg.org), which does every cut, join and measurement here.
- **Remotion** (https://www.remotion.dev), the React-to-video renderer behind the second engine. Free for individuals and companies of up to 3 people; check its license before using it at a bigger company.
- **GSAP** (https://gsap.com), the animation library the Herk kit uses.
- **Pillow** (https://python-pillow.org) and **NumPy** (https://numpy.org), used by the template and add-on scripts.
- **OpenCV** (https://opencv.org) and **PyObjC** (https://pyobjc.readthedocs.io), which the safe-zone check uses to read frames and the words on them with the Mac's own text reader.

Worth knowing about, not included:

- **add-zooms** by Louise de Sadeleer (https://github.com/louisedesadeleer/add-zooms, MIT): punch-in zooms and slow pushes on a finished talking-head clip.
- **rea-video** by JuneYaooo (https://github.com/JuneYaooo/rea-video, Apache-2.0): breaks any video down shot by shot and says how each shot was made. The `copy-a-style` skill can use it for a deeper breakdown, installed from its own page.
- **video-use** by Browser Use (https://github.com/browser-use/video-use, MIT): conversational video editing.
