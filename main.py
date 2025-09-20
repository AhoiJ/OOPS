from moviepy.editor import VideoFileClip, CompositeVideoClip, TextClip
import whisper_timestamped as whisper



def get_transcribed_text(filename):
    audio = whisper.load_audio(filename)
    # if not on a capable desktop, use ->
    # model = whisper.load_model("small", device="cpu")
    model = whisper.load_model("medium")
    result = whisper.transcribe(model, audio, language="en")

    return result


# this needs to "print" a sentence at at time, but 
# only display words when they have been said
# and keep them visible until the next sentence.
def get_text_clips(text):
    text_clip_array = []
    segments = text["segments"]
    for segment in segments:
        for word in segment["words"]:
            text_clip_array.append(
                TextClip(
                    word["text"],
                    fontsize=90,
                    stroke_color='black',
                    stroke_width=5,
                    color='white'
                    #font="Arial-Bold"
                ).set_start(word["start"])
                .set_end(word["end"])
                .set_position("center")
            )
    return text_clip_array



def get_text_clips2(text, max_words_per_line=8):
    text_clip_array = []
    segments = text["segments"]

    for i, segment in enumerate(segments):
        words = segment["words"]
        sentence_start = words[0]["start"]

        # Sentence ends when next sentence starts, or at last word's end
        if i + 1 < len(segments):
            sentence_end = segments[i + 1]["words"][0]["start"]
        else:
            sentence_end = words[-1]["end"]

        # Split words into lines for layout
        word_texts = [word["text"] for word in words]
        lines = []
        for j in range(0, len(word_texts), max_words_per_line):
            lines.append(word_texts[j:j + max_words_per_line])

        # Create clips for each word, positioned by line and word index
        for line_index, line in enumerate(lines):
            for word_index, word_text in enumerate(line):
                # Find the actual word object to get timing
                word_obj = next(w for w in words if w["text"] == word_text)

                # Positioning: stack words vertically by line, and offset horizontally
                x_offset = word_index * 50  # adjust spacing as needed
                y_offset = line_index * 40  # line spacing

                clip = TextClip(
                    word_text,
                    fontsize=22,
                    color='white',
                    stroke_color='black',
                    stroke_width=1,
                    font="Arial"
                ).set_start(word_obj["start"]) \
                 .set_end(sentence_end) \
                 .set_position(('center', 'bottom'))

                text_clip_array.append(clip)

    return text_clip_array


def get_text_clips3(text, video_size=(1280, 720), margin_bottom=40, line_spacing=35):
    video_width, video_height = video_size  # ✅ Unpack video dimensions
    text_clip_array = []
    segments = text["segments"]

    for i, segment in enumerate(segments):
        words = segment["words"]
        sentence_start = words[0]["start"]

        # Sentence ends when next sentence starts, or at last word's end
        if i + 1 < len(segments):
            sentence_end = segments[i + 1]["words"][0]["start"]
        else:
            sentence_end = words[-1]["end"]

        x_cursor = 0
        line_index = 0
        line_clips = []

        for word in words:
            word_text = word["text"]
            word_start = word["start"]

            clip = TextClip(
                word_text,
                fontsize=22,
                color='white',
                stroke_color='black',
                stroke_width=1,
                font="Arial"
            ).set_start(word_start) \
             .set_end(sentence_end)

            word_width, word_height = clip.size

            # Wrap to next line if needed
            if x_cursor + word_width > video_width - 40:  # 40px margin
                line_index += 1
                x_cursor = 0

            y_offset = video_height - margin_bottom - (line_index * line_spacing)
            clip = clip.set_position((x_cursor, y_offset))

            x_cursor += word_width + 10  # spacing between words
            line_clips.append(clip)

        text_clip_array.extend(line_clips)

    return text_clip_array



filename = "./Deadstream.mp4"

# load video clip as VideoFileClip
original_clip = VideoFileClip(filename)
# Transcribe video using whisper
transcribed_text = get_transcribed_text(filename)
# use transcription to generate TextClips for each word
#text_clips = get_text_clips3(transcribed_text)
text_clips = get_text_clips3(transcribed_text, video_size=original_clip.size)
# Combine original clip with the textclips
final_video = CompositeVideoClip([original_clip] + text_clips)
final_video.write_videofile("Deadstream_with_subtitles.mp4")