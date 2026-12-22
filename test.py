
import asyncio
import edge_tts

async def main():

    # Hindi Female Voice
    hindi_text = "नमस्ते गौरव! मैं LEADEX हूँ। अब मैं आपसे हिंदी में बात कर सकती हूँ।"

    hindi_voice = "hi-IN-SwaraNeural"

    hindi = edge_tts.Communicate(
        hindi_text,
        hindi_voice
    )

    await hindi.save("hindi_test.mp3")

    print("Hindi voice saved successfully!")

    # English Female Voice
    english_text = "Hello Gaurav! I am LEADEX. I can now speak English too."

    english_voice = "en-IN-NeerjaNeural"

    english = edge_tts.Communicate(
        english_text,
        english_voice
    )

    await english.save("english_test.mp3")

    print("English voice saved successfully!")

asyncio.run(main())
