from moviepy.editor import VideoFileClip, CompositeVideoClip, TextClip
import whisper_timestamped as whisper


# Look into from moviepy.video.tools.subtitles import SubtitlesClip


def get_transcribed_text(filename):
    audio = whisper.load_audio(filename)
    # if not on a capable desktop, use ->
    # model = whisper.load_model("small", device="cpu")
    model = whisper.load_model("medium")
    result = whisper.transcribe(model, audio, language="en")

    return result

def get_text_clips(text, video_size=(1280, 720), margin_bottom=22, line_spacing=44):
    video_width, video_height = video_size

    max_words = max(len(seg["words"]) for seg in text["segments"])
    max_lines = max_words
    available_space = video_height - margin_bottom
    max_line_height = 50

    if max_lines * max_line_height > available_space:
        line_spacing = max(44, available_space // max_lines)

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

        # First pass: measure how many lines we'll need
        x_cursor = video_width // 5
        line_index = 0
        line_clips = []

        for word in words:
            clip = TextClip(word["text"], fontsize=44, font="Arial")
            word_width, _ = clip.size

            if x_cursor + word_width > video_width - 40:
                line_index += 1
                x_cursor = video_width // 5
            x_cursor += word_width + 10

        total_lines = line_index + 1  # include the first line

        # Second pass: create clips with correct vertical offset
        x_cursor = video_width // 5
        line_index = 0

        for word in words:
            word_text = word["text"]
            word_start = word["start"]

            clip = TextClip(
                word_text,
                fontsize=44,
                color='white',
                font="Arial"
            ).set_start(word_start) \
             .set_end(sentence_end)

            word_width, word_height = clip.size

            if x_cursor + word_width > video_width - 40:
                line_index += 1
                x_cursor = video_width // 5

            # Stack upward from bottom, reserving space for all lines
            block_height = total_lines * line_spacing
            base_y = video_height - margin_bottom - block_height
            y_offset = base_y + (line_index * line_spacing)

            clip = clip.set_position((x_cursor, y_offset))
            x_cursor += word_width + 10
            line_clips.append(clip)

        text_clip_array.extend(line_clips)

    return text_clip_array



filename = "./Deadstream.mp4"

testfilename = "./house_example.mp4"

# for full video

'''
# load video clip as VideoFileClip
original_clip = VideoFileClip(testfilename)
# Transcribe video using whisper
transcribed_text = get_transcribed_text(testfilename)
# use transcription to generate TextClips for each word
#text_clips = get_text_clips3(transcribed_text)
text_clips = get_text_clips(transcribed_text, video_size=original_clip.size)
# Combine original clip with the textclips
final_video = CompositeVideoClip([original_clip] + text_clips)
final_video.write_videofile("test.mp4")


'''
# Testing  video

# Load full video
original_clip = VideoFileClip(filename)
# Trim to first 3 minutes (180 seconds)
test_clip = original_clip.subclip(0, 180)
test_clip.write_videofile("temp_trimmed.mp4", codec="libx264", fps=24)
# video transcription
transcribed_text = get_transcribed_text("temp_trimmed.mp4")

# Generate subtitles for this shorter clip
text_clips = get_text_clips(transcribed_text, video_size=test_clip.size)
text_clips = [clip for clip in text_clips if clip.end <= 180]
# Overlay subtitles
final = CompositeVideoClip([test_clip] + text_clips)

# Export test version
final.write_videofile("test_output.mp4")
