from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import parse_qs, urlparse

from flask import Flask, jsonify, render_template_string, request

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None  # type: ignore

APP_TITLE = "Russian Native Clip & Word Explorer"
APP_SUBTITLE = (
    "Search any Russian word, load your beginner word bank, find real YouTube "
    "clips with Russian subtitles, jump to the exact timestamp, and see how "
    "natives actually use it."
)

BASE_DIR = Path(__file__).resolve().parent
WORDS_FILE = BASE_DIR / "words.json"
VIDEOS_FILE = BASE_DIR / "videos.json"

DEFAULT_WORDS: List[Dict[str, str]] = [
    {
        "word": "привет",
        "translation": "hi / hello (informal)",
        "pos": "interjection",
        "level": "A1",
        "register": "Casual / Friendly",
        "native_note": "Used with friends, peers, and family. Never use it with bosses, teachers, or strangers—use 'здравствуйте' instead.",
        "example": "Привет, как дела?",
    },
    {
        "word": "понимать",
        "translation": "to understand",
        "pos": "verb (imperfective)",
        "level": "A1",
        "register": "Neutral (all situations)",
        "native_note": "Commonly appears in present tense ('я понимаю', 'ты понимаешь?') or negative ('не понимаю'). Pair with perfective 'понять' for a single realization.",
        "example": "Я тебя хорошо понимаю.",
    },
    {
        "word": "нужно",
        "translation": "need to / necessary",
        "pos": "predicative adverb",
        "level": "A1",
        "register": "Neutral / Everyday",
        "native_note": "Used with Dative case for the person who needs something ('мне нужно', 'тебе нужно') + infinitive verb or noun.",
        "example": "Мне нужно купить воду.",
    },
    {
        "word": "давай",
        "translation": "let's / come on / okay (bye)",
        "pos": "particle / verb form",
        "level": "A1",
        "register": "Casual / Spoken",
        "native_note": "One of the most versatile spoken Russian words: suggests an action ('давай пойдём'), encourages someone ('давай!'), or ends a phone call ('ну ладно, давай!').",
        "example": "Давай встретимся завтра.",
    },
    {
        "word": "вообще",
        "translation": "in general / at all / actually",
        "pos": "adverb / filler particle",
        "level": "A2",
        "register": "Spoken / Conversational",
        "native_note": "Natives drop 'вообще' constantly for emphasis: 'вообще не знаю' (I have no idea at all) or 'вообще круто!' (totally cool!).",
        "example": "Я вообще не понимаю, что происходит.",
    },
    {
        "word": "кстати",
        "translation": "by the way",
        "pos": "parenthetical word",
        "level": "A2",
        "register": "Neutral / Conversational",
        "native_note": "Used to smoothly switch topics or add a related thought mid-conversation. Always separated by commas in writing.",
        "example": "Кстати, ты уже посмотрел этот фильм?",
    },
]

DEFAULT_VIDEOS: List[Dict[str, str]] = [
    {
        "video_id": "2_P-1c5L3wI",
        "title": "Russian Conversation Practice — Everyday Phrases",
        "channel": "Russian Starter Channel",
    },
]

app = Flask(__name__)

# In-memory transcript cache so repeated searches on Render are instant
TRANSCRIPT_CACHE: Dict[str, List[Dict[str, Any]]] = {}


def load_json_list(path: Path, fallback: List[Dict[str, str]]) -> List[Dict[str, str]]:
    if not path.is_file():
        return list(fallback)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            cleaned: List[Dict[str, str]] = []
            for item in raw:
                if isinstance(item, dict) and str(item.get("word", "") or item.get("video_id", "")).strip():
                    cleaned.append({str(k): str(v) for k, v in item.items() if v is not None})
            return cleaned if cleaned else list(fallback)
    except Exception:
        pass
    return list(fallback)


def extract_youtube_id(raw_value: str) -> str:
    val = (raw_value or "").strip()
    if not val:
        return ""
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", val):
        return val
    try:
        parsed = urlparse(val)
        host = (parsed.hostname or "").lower()
        if "youtu.be" in host:
            cand = parsed.path.strip("/").split("/")[0]
            if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand):
                return cand
        if "youtube.com" in host:
            qs_v = parse_qs(parsed.query).get("v", [])
            if qs_v and re.fullmatch(r"[A-Za-z0-9_-]{11}", qs_v[0]):
                return qs_v[0]
            parts = [p for p in parsed.path.split("/") if p]
            for idx, part in enumerate(parts):
                if part in ("embed", "shorts", "v") and idx + 1 < len(parts):
                    cand = parts[idx + 1]
                    if re.fullmatch(r"[A-Za-z0-9_-]{11}", cand):
                        return cand
    except Exception:
        pass
    return ""


def normalize_russian(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower().replace("ё", "е"))


def build_russian_search_pattern(query_word: str, match_forms: bool = True) -> re.Pattern[str]:
    clean = normalize_russian(query_word)
    tokens = [re.escape(tok) for tok in clean.split() if tok]
    if not tokens:
        return re.compile(r"$^")

    if len(tokens) > 1 or not match_forms:
        phrase = r"\s+".join(tokens)
        return re.compile(rf"(?<![а-яa-z0-9_]){phrase}(?![а-яa-z0-9_])", re.IGNORECASE)

    word = clean
    # Light Russian stem trimming so inflected forms (e.g., делать -> делает/делал) also match
    stem = word
    if len(word) >= 5:
        for suffix in (
            "иться", "аться", "яться", "еться", "овать", "евать",
            "ать", "ять", "еть", "ить", "уть", "ыть",
            "ий", "ый", "ой", "ая", "яя", "ое", "ее", "ые", "ие",
            "ом", "ем", "ой", "ей", "у", "ю", "а", "я", "ы", "и", "е", "о",
        ):
            if word.endswith(suffix) and len(word) - len(suffix) >= 3:
                stem = word[: -len(suffix)]
                break

    escaped_stem = re.escape(stem)
    return re.compile(rf"(?<![а-яa-z0-9_]){escaped_stem}[а-я]{{0,5}}(?![а-яa-z0-9_])", re.IGNORECASE)


def fetch_russian_transcript(video_id: str) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    if video_id in TRANSCRIPT_CACHE:
        return TRANSCRIPT_CACHE[video_id], None

    if YouTubeTranscriptApi is None:
        return [], "youtube-transcript-api is not installed on this server."

    try:
        # Support both newer (instance .fetch/.list) and older (.get_transcript) youtube-transcript-api versions
        if hasattr(YouTubeTranscriptApi, "list"):
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            try:
                transcript = transcript_list.find_transcript(["ru"])
            except Exception:
                transcript = transcript_list.find_generated_transcript(["ru"])
            raw_snippets = transcript.fetch()
            normalized: List[Dict[str, Any]] = []
            for item in raw_snippets:
                if isinstance(item, dict):
                    txt = str(item.get("text", "")).strip()
                    start = float(item.get("start", 0.0))
                    dur = float(item.get("duration", 0.0))
                else:
                    txt = str(getattr(item, "text", "")).strip()
                    start = float(getattr(item, "start", 0.0))
                    dur = float(getattr(item, "duration", 0.0))
                if txt:
                    normalized.append({"text": txt, "start": start, "duration": dur})
        else:
            raw_snippets = YouTubeTranscriptApi.get_transcript(video_id, languages=["ru"])  # type: ignore
            normalized = [
                {
                    "text": str(item.get("text", "")).strip(),
                    "start": float(item.get("start", 0.0)),
                    "duration": float(item.get("duration", 0.0)),
                }
                for item in raw_snippets
                if str(item.get("text", "")).strip()
            ]

        TRANSCRIPT_CACHE[video_id] = normalized
        return normalized, None
    except Exception as exc:
        return [], f"No Russian subtitles available for {video_id} ({exc})."


def search_clips_in_videos(
    query_word: str,
    video_entries: List[Dict[str, str]],
    match_forms: bool = True,
    max_clips: int = 25,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    pattern = build_russian_search_pattern(query_word, match_forms=match_forms)
    matches: List[Dict[str, Any]] = []
    warnings: List[str] = []

    for vid_info in video_entries:
        if len(matches) >= max_clips:
            break
        vid = extract_youtube_id(vid_info.get("video_id", ""))
        if not vid:
            continue
        title = vid_info.get("title") or f"YouTube Video ({vid})"
        channel = vid_info.get("channel") or "YouTube"

        snippets, err = fetch_russian_transcript(vid)
        if err:
            warnings.append(f"{title}: {err}")
            continue

        for idx, snip in enumerate(snippets):
            line_for_search = snip["text"].replace("ё", "е").replace("Ё", "Е")
            if pattern.search(line_for_search):
                prev_txt = snippets[idx - 1]["text"] if idx > 0 else ""
                next_txt = snippets[idx + 1]["text"] if idx + 1 < len(snippets) else ""
                full_context = " ".join(part for part in (prev_txt, snip["text"], next_txt) if part).strip()
                start_sec = max(0, int(snip["start"]) - 1)
                matches.append(
                    {
                        "video_id": vid,
                        "title": title,
                        "channel": channel,
                        "start_sec": start_sec,
                        "timestamp_label": f"{start_sec // 60:02d}:{start_sec % 60:02d}",
                        "matched_line": snip["text"],
                        "context_line": full_context,
                        "youtube_url": f"https://www.youtube.com/watch?v={vid}&t={start_sec}s",
                        "embed_url": f"https://www.youtube.com/embed/{vid}?start={start_sec}&autoplay=0",
                    }
                )
                if len(matches) >= max_clips:
                    break

    return matches, warnings


def build_native_usage_card(query_word: str, word_bank: List[Dict[str, str]]) -> Dict[str, str]:
    q_norm = normalize_russian(query_word)
    for entry in word_bank:
        if normalize_russian(entry.get("word", "")) == q_norm:
            return {
                "word": entry.get("word", query_word),
                "translation": entry.get("translation", "Matched from your Russian word list"),
                "pos": entry.get("pos", "Russian vocabulary item"),
                "level": entry.get("level", "A1–A2"),
                "register": entry.get("register", "Everyday Spoken Russian"),
                "native_note": entry.get(
                    "native_note",
                    "Listen closely to the intonation and surrounding words in each clip to see how natives naturally place it.",
                ),
                "example": entry.get("example", ""),
            }

    # Heuristic grammar & usage hints if the searched word is not yet in words.json
    pos_guess = "Russian word / phrase"
    usage_tip = (
        "Check the highlighted line and one sentence before/after to see whether the speaker uses it "
        "casually with friends or politely with strangers."
    )
    if q_norm.endswith(("ться", "тись")):
        pos_guess = "Reflexive verb infinitive (-ться)"
        usage_tip = "Reflexive verbs often show an action directed back at the subject or a spontaneous state. Watch how it changes endings by person/tense."
    elif q_norm.endswith(("ать", "ять", "еть", "ить", "уть", "ыть", "ти")):
        pos_guess = "Verb (infinitive form)"
        usage_tip = "In real speech, natives usually conjugate this verb by person/tense unless it follows modal words like 'можно', 'нужно', or 'хочу'."
    elif q_norm.endswith(("о", "е")) and len(q_norm) >= 4:
        pos_guess = "Adverb or short predicative"
        usage_tip = "Often used to describe how an action happens or to express a state ('мне холодно', 'это важно')."

    return {
        "word": query_word.strip(),
        "translation": "Custom search word (not yet in words.json)",
        "pos": pos_guess,
        "level": "Custom",
        "register": "Check clip context",
        "native_note": usage_tip,
        "example": "",
    }


HTML_TEMPLATE = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{{ app_title }}</title>
  <style>
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 16px;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      line-height: 1.5;
    }
    .wrap { max-width: 1020px; margin: 0 auto; }
    .card {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 18px;
      margin-bottom: 16px;
    }
    h1 { margin: 0 0 6px 0; font-size: 1.55rem; color: #ffffff; }
    h2 { margin: 0 0 10px 0; font-size: 1.15rem; color: #e2e8f0; }
    .sub { color: #94a3b8; margin: 0; font-size: 0.95rem; }
    label { display: block; font-weight: 600; margin: 12px 0 6px 0; color: #cbd5e1; }
    input[type="text"], textarea {
      width: 100%;
      padding: 11px 13px;
      border: 1px solid #475569;
      border-radius: 10px;
      font-size: 1rem;
      background: #0f172a;
      color: #f8fafc;
    }
    textarea { min-height: 92px; resize: vertical; }
    .row-flex {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      margin-top: 12px;
    }
    .btn {
      display: inline-block;
      padding: 11px 18px;
      border: none;
      border-radius: 10px;
      background: #2563eb;
      color: #ffffff;
      font-size: 0.98rem;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
    }
    .btn:hover { background: #1d4ed8; }
    .btn-ghost {
      background: #334155;
      color: #e2e8f0;
      padding: 7px 12px;
      font-size: 0.88rem;
      border-radius: 8px;
      text-decoration: none;
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 10px;
    }
    .chip {
      background: #0f172a;
      border: 1px solid #475569;
      color: #93c5fd;
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.9rem;
      text-decoration: none;
      cursor: pointer;
    }
    .chip:hover { border-color: #60a5fa; color: #ffffff; }
    .usage-box {
      background: #0f172a;
      border-left: 4px solid #3b82f6;
      border-radius: 10px;
      padding: 14px;
    }
    .badge {
      display: inline-block;
      background: #1d4ed8;
      color: #ffffff;
      font-size: 0.78rem;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 6px;
      margin-right: 6px;
    }
    .clips-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 16px;
    }
    @media (min-width: 760px) {
      .clips-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    .clip-card {
      background: #0f172a;
      border: 1px solid #334155;
      border-radius: 12px;
      overflow: hidden;
    }
    .video-frame {
      position: relative;
      width: 100%;
      padding-top: 56.25%;
      background: #000000;
    }
    .video-frame iframe {
      position: absolute;
      top: 0; left: 0; width: 100%; height: 100%;
      border: 0;
    }
    .clip-body { padding: 14px; }
    .clip-title { font-weight: 700; font-size: 0.98rem; margin: 0 0 4px 0; }
    .clip-meta { color: #94a3b8; font-size: 0.84rem; margin-bottom: 10px; }
    .sub-line {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 8px;
      padding: 10px;
      font-size: 0.96rem;
      color: #f8fafc;
      margin-bottom: 8px;
    }
    .warn-box {
      background: #422006;
      border: 1px solid #a16207;
      color: #fef08a;
      padding: 10px 12px;
      border-radius: 8px;
      font-size: 0.88rem;
      margin-bottom: 12px;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>{{ app_title }}</h1>
      <p class="sub">{{ app_subtitle }}</p>
      <p class="sub" style="margin-top:6px;">
        Loaded word bank: <strong>{{ word_count }}</strong> word(s) | Video sources: <strong>{{ video_count }}</strong>
      </p>
    </div>

    <form class="card" method="get" action="/">
      <label for="q">Search a Russian word or phrase</label>
      <input id="q" name="q" type="text" value="{{ query_word }}" placeholder="Например: привет, понимать, нужно, давай, вообще..." />

      <label for="extra_videos">Optional: Paste YouTube video links or IDs (one per line) to search right now</label>
      <textarea id="extra_videos" name="extra_videos" placeholder="https://www.youtube.com/watch?v=...">{{ extra_videos }}</textarea>

      <div class="row-flex">
        <label style="margin:0; display:flex; align-items:center; gap:8px; font-weight:500;">
          <input type="checkbox" name="match_forms" value="1" {% if match_forms %}checked{% endif %} />
          Match word endings/forms (stem search)
        </label>
        <button class="btn" type="submit">Find Native Clips &amp; Usage</button>
      </div>

      {% if quick_words %}
        <div style="margin-top:14px;">
          <span class="sub">Quick click from your word bank:</span>
          <div class="chips">
            {% for item in quick_words %}
              <a class="chip" href="/?q={{ item.word | urlencode }}&match_forms=1">{{ item.word }}</a>
            {% endfor %}
          </div>
        </div>
      {% endif %}
    </form>

    {% if query_word %}
      <div class="card">
        <h2>How Natives Use: "{{ usage_card.word }}"</h2>
        <div class="usage-box">
          <div style="margin-bottom:8px;">
            <span class="badge">{{ usage_card.level }}</span>
            <span class="badge" style="background:#0f766e;">{{ usage_card.pos }}</span>
            <span class="badge" style="background:#6d28d9;">{{ usage_card.register }}</span>
          </div>
          <p style="margin:6px 0;"><strong>Meaning:</strong> {{ usage_card.translation }}</p>
          <p style="margin:6px 0;"><strong>Native Usage Note:</strong> {{ usage_card.native_note }}</p>
          {% if usage_card.example %}
            <p style="margin:6px 0 0 0;"><strong>Natural Example:</strong> {{ usage_card.example }}</p>
          {% endif %}
        </div>
      </div>

      <div class="card">
        <h2>Video Clips Found ({{ clips | length }})</h2>

        {% if warnings %}
          <div class="warn-box">
            <strong>Notes while checking video subtitles:</strong>
            <ul style="margin:6px 0 0 18px; padding:0;">
              {% for w in warnings[:5] %}
                <li>{{ w }}</li>
              {% endfor %}
            </ul>
          </div>
        {% endif %}

        {% if clips %}
          <div class="clips-grid">
            {% for clip in clips %}
              <div class="clip-card">
                <div class="video-frame">
                  <iframe
                    src="{{ clip.embed_url }}"
                    title="{{ clip.title }}"
                    loading="lazy"
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowfullscreen>
                  </iframe>
                </div>
                <div class="clip-body">
                  <div class="clip-title">{{ clip.title }}</div>
                  <div class="clip-meta">{{ clip.channel }} &bull; Starts at {{ clip.timestamp_label }}</div>
                  <div class="sub-line"><strong>Subtitle line:</strong> {{ clip.matched_line }}</div>
                  <p class="sub" style="margin-bottom:10px;"><strong>Context:</strong> {{ clip.context_line }}</p>
                  <a class="btn-ghost" href="{{ clip.youtube_url }}" target="_blank" rel="noopener">Open on YouTube at {{ clip.timestamp_label }}</a>
                </div>
              </div>
            {% endfor %}
          </div>
        {% else %}
          <p class="sub">
            No matching Russian subtitle lines were found in the current video list for "{{ query_word }}".
            Add Russian YouTube video URLs with Russian captions in <code>videos.json</code> or the box above, then search again.
          </p>
        {% endif %}
      </div>
    {% endif %}
  </div>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def index() -> str:
    word_bank = load_json_list(WORDS_FILE, DEFAULT_WORDS)
    video_bank = load_json_list(VIDEOS_FILE, DEFAULT_VIDEOS)

    query_word = request.args.get("q", "").strip()
    extra_videos_raw = request.args.get("extra_videos", "").strip()
    match_forms = request.args.get("match_forms", "1") == "1"

    combined_videos = list(video_bank)
    if extra_videos_raw:
        for idx, line in enumerate(extra_videos_raw.splitlines(), start=1):
            vid = extract_youtube_id(line)
            if vid:
                combined_videos.insert(
                    0,
                    {
                        "video_id": vid,
                        "title": f"Custom Video #{idx} ({vid})",
                        "channel": "Pasted YouTube Link",
                    },
                )

    clips: List[Dict[str, Any]] = []
    warnings: List[str] = []
    usage_card: Dict[str, str] = {}

    if query_word:
        usage_card = build_native_usage_card(query_word, word_bank)
        clips, warnings = search_clips_in_videos(
            query_word=query_word,
            video_entries=combined_videos,
            match_forms=match_forms,
            max_clips=25,
        )

    return render_template_string(
        HTML_TEMPLATE,
        app_title=APP_TITLE,
        app_subtitle=APP_SUBTITLE,
        word_count=len(word_bank),
        video_count=len(combined_videos),
        query_word=query_word,
        extra_videos=extra_videos_raw,
        match_forms=match_forms,
        quick_words=word_bank[:30],
        usage_card=usage_card,
        clips=clips,
        warnings=warnings,
    )


@app.route("/api/search", methods=["GET"])
def api_search():
    query_word = request.args.get("q", "").strip()
    if not query_word:
        return jsonify({"error": "Missing query parameter 'q'"}), 400
    word_bank = load_json_list(WORDS_FILE, DEFAULT_WORDS)
    video_bank = load_json_list(VIDEOS_FILE, DEFAULT_VIDEOS)
    clips, warnings = search_clips_in_videos(query_word, video_bank, match_forms=True)
    return jsonify(
        {
            "query": query_word,
            "usage": build_native_usage_card(query_word, word_bank),
            "clips": clips,
            "warnings": warnings,
        }
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
