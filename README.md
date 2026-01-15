# Simple Video/Audio Transcriber

Simple script to transcribe video (.ts, .mp4) or audio (.mp3) files using Google Gemini AI.

## English

### Setup
1. Install Python.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file and add your Google Gemini API key:
   ```
   GEMINI_API_KEY=your_api_key_here
   ```

### Usage
Run the script with your file:
```bash
python transcribe.py video.mp4
```

The transcript will be saved as a `.txt` file in the same folder.

**Options:**
- `--model "gemini-1.5-pro"` : Use a specific model (default: gemini-2.5-flash).
- `-o output.txt` : Save to a specific file.

---

## 한국어 (Korean)

### 설정 방법 (Setup)
1. Python을 설치하세요.
2. 필요한 라이브러리를 설치하세요:
   ```bash
   pip install -r requirements.txt
   ```
3. `.env` 파일을 만들고 Google Gemini API 키를 입력하세요:
   ```
   GEMINI_API_KEY=여기에_API_키_입력
   ```

### 사용법
파일 경로와 함께 스크립트를 실행하세요:
```bash
python transcribe.py video.mp4
```

스크립트가 완료되면 같은 폴더에 `.txt` 파일로 저장됩니다.

**옵션:**
- `--model "gemini-1.5-pro"` : 특정 모델 사용 (기본값: gemini-2.5-flash).
- `-o output.txt` : 저장할 파일 이름 지정.
