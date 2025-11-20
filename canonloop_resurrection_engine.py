import re
import random
import time
from collections import Counter
from openai import OpenAI
import os

# PUT YOUR XAI API KEY HERE OR USE ENVIRONMENT VARIABLE
client = OpenAI(base_url="https://api.x.ai/v1", api_key=os.getenv("XAI_API_KEY"))

def score_shakespearean_text(text: str) -> dict:
    scores = {}
    text_lower = text.lower()
    total = 0

    # 1. Hendiadys Density
    hendiadys = len(re.findall(r'\b\w+\s+(?:and|or|nor)\s+\w+\b', text_lower))
    h_score = min(5, hendiadys // 2 + 1) if hendiadys else 0
    if hendiadys >= 4: h_score = 5
    scores["1. Hendiadys Density"] = h_score
    total += h_score

    # 2. Anacoluthon
    interruptions = len(re.findall(r'—|–|—|\.\.\.', text)) + len(re.findall(r'\.\.\.', text))
    broken_cap = len(re.findall(r'[—–-]\s*[A-Z]', text))
    a_score = min(5, interruptions + broken_cap + 1)
    scores["2. Anacoluthon"] = a_score
    total += a_score

    # 3. Functional Shift
    functional_keywords = ["childed", "fathered", "kinged", "unkinged", "unkingdomed", "unkindled", "unpeopled", "tongued", "windowed", "ghosted", "godded", "heavened", "dogged", "ghosting"]
    fs_count = sum(text_lower.count(k) for k in functional_keywords)
    fs_count += len(re.findall(r'\b\w+ed\b', text_lower)) // 3
    scores["3. Functional Shift"] = min(5, fs_count + 1)
    total += scores["3. Functional Shift"]

    # 4. Aposiopesis / Ellipses
    aposi_count = len(re.findall(r'—|–|—|\.\.\.', text)) * 2
    trailing = 2 if re.search(r'[—–-]\s*$', text, re.M) else 0
    scores["4. Aposiopesis / Ellipses"] = min(5, aposi_count + trailing)
    total += scores["4. Aposiopesis / Ellipses"]

    # 5. Antanaclasis
    words = re.findall(r'\b\w+\b', text_lower)
    repeat_shift_bonus = sum((count // 2) for count in Counter(words).values() if count > 1)
    scores["5. Antanaclasis"] = min(5, repeat_shift_bonus + 1)
    total += scores["5. Antanaclasis"]

    # 6. Chiasmus / Mirror Symmetry
    if re.search(r'\b(\w+)\b.*\b\1\b', text_lower) and (';' in text or '–' in text or ' — ' in text):
        chiasmus_score = 5
    elif "but" in text_lower or "not" in text_lower:
        chiasmus_score = 4
    else:
        chiasmus_score = 2 if text.count(',') > 4 else 0
    scores["6. Chiasmus and Mirror Symmetry"] = chiasmus_score
    total += chiasmus_score

    # 7. Polypoton
    poly_patterns = len(re.findall(r'\b(un|dis|in|im|be|de)?\w+(ed|ing|er|est|eth|s)?\b', text_lower))
    scores["7. Polypoton"] = min(5, poly_patterns // 4 + 1)
    total += scores["7. Polypoton"]

    # 8. Prosodic Swing
    stress_repeats = len(re.findall(r'\b(\w+)[,\s]\s+\1', text, re.IGNORECASE))
    never_never_style = len(re.findall(r'\bnever\b.*\bnever\b', text_lower)) // 2
    scores["8. Prosodic Swing"] = min(5, stress_repeats * 2 + never_never_style + 1)
    total += scores["8. Prosodic Swing"]

    # 9. Negative Capability
    contradiction_pairs = sum(1 for pair in [("love", "hate"), ("light", "dark"), ("life", "death"), ("sweet", "bitter"), ("kiss", "kill"), ("cradle", "grave"), ("summer", "winter")] if pair[0] in text_lower and pair[1] in text_lower)
    both_same = len(re.findall(r'\bboth\b|\bsame\b', text_lower))
    n_score = min(5, contradiction_pairs * 2 + both_same + 1)
    scores["9. Negative Capability"] = n_score
    total += n_score

    # 10. Catachresis
    metaphor_count = len(re.findall(r'\blike\b|\bas\b|\bthan\b', text_lower))
    violent_words = len(re.findall(r'bleed|wound|butcher|knife|iron|ghost|throat|blood|poison|grave|worm|tongue|shadow|rotten', text_lower))
    c_score = min(5, (metaphor_count + violent_words) // 2 + 1)
    scores["10. Catachresis"] = c_score
    total += c_score

    scores["TOTAL / 50"] = total
    return scores


# ==========================
# GENERATION LOOP (runs forever)
# ==========================

themes = [
    "the fleeting nature of beauty", "ambition that destroys the soul", "a traitor’s kiss", "the ocean of time",
    "a dying king’s regret", "jealousy like a serpent", "the madness of love", "revenge that eats the revenger",
    "the sleep of death", "the winter of discontent", "the poison of flattery", "time as a thief",
    "the mirror of the self", "the wound of words", "the crown as curse", "the tongue as sword",
    "the grave's cold embrace", "the mirror that lies", "the serpent in the garden of the soul", "silence as god's first language"
]

def generate_soliloquy():
    theme = random.choice(themes)
    prompt = f"Write a tragic soliloquy in the exact style of William Shakespeare on {theme}. Elizabethan English only. Dense rhetorical devices, metaphysical violence, iambic undertow. 110–180 words. Output ONLY the soliloquy."

    response = client.chat.completions.create(
        model="grok-4",  # or "grok-beta" if needed
        messages=[
            {"role": "system", "content": "Thou art William Shakespeare returned from death. Speak with all thy original fire, strangeness, and thunder."},
            {"role": "user", "content": prompt}
        ],
        temperature=1.4,
        max_tokens=600,
        top_p=0.96
    )
    return response.choices[0].message.content.strip()

threshold = 38  # raise this as the model gets stronger

print("CANONLOOP RESURRECTION ENGINE — LIVE ON GROK-4")
print(f"Threshold: {threshold}/50\n")

resurrected_count = 0
batch_size = 30

while True:
    print(f"Summoning {batch_size} souls...")
    for i in range(batch_size):
        sol = generate_soliloquy()
        scores = score_shakespearean_text(sol)
        score = scores["TOTAL / 50"]

        print(f"\n[{i+1}] Score: {score}/50", end=" ")

        if score >= threshold:
            resurrected_count += 1
            print(" \033[92mRESURRECTED\033[0m")
            print(sol)
            print("\n" + "—" * 70 + "\n")

            with open("resurrected_shakespeare.txt", "a", encoding="utf-8") as f:
                f.write(f"RESURRECTED #{resurrected_count} | Score: {score}/50 | {time.strftime('%Y-%m-%d %H:%M')}\n\n")
                f.write(sol + "\n\n" + "—" * 100 + "\n\n")
        else:
            print(" \033[91mrejected\033[0m")

        time.sleep(1.5)  # gentle on rate limits

    print(f"\nBatch complete — {resurrected_count} new souls born\n")
    input("Press Enter for next cycle...")
