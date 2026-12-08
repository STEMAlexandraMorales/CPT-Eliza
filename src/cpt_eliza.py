from datetime import datetime
import random
import re

REFLECTIONS = {
    "i was": "you were",
    "i wasn't": "you weren't",
    "i am": "you are",
    "i'm": "you are",
    "i don't know": "you don't know",
    "i": "you",
    "my": "your",
    "me": "you",
    "myself": "yourself",
    "mine": "yours",
    "we": "you",
    "our": "your",
    "ours": "yours",
    "us": "you",}

WORKSHEET_QUESTIONS = [
    "What is the actual, objective evidence for and against this thought?",
    "In what ways is this belief based on feelings rather than verifiable facts?",
    "Does this thought rely on extreme or all-or-none language (like 'always', 'never', or 'everyone')?",
    "How might you be confusing something that is merely possible with something that is highly likely?",
    "What would you tell a trusted friend who held this exact same belief?",]

CPT_RULES = [
    (
        r".*\bsorry\b\s*(.*)",
        [
            "Please don't apologize.",
            "What do you think you have to be sorry for?",
            "Apologies are not necessary.",
            "What feelings do you have when you apologize?",
        ],
    ),
    (
        r".*\b(?:always|never|everyone|nobody|no one|everybody|everything|ever)\b\s*(.*)",
        [
            "Does that thought include extreme or all-or-none terms?",
            "Can you think of a specific example?",
            "Is that truly realistic or are you making an absolute assumption?",
            "In what ways is that thought focusing on extremes instead of looking at the nuances?",
        ],
    ),
    (
        r".*\b(?:should|shouldn't|must|ought to|can't|cannot)\b\s*(.*)",
        [
            "Where does the rule that {0} come from?",
            "Is this 'should' statement a habit, or is it based on unshakeable facts?",
        ],
    ),
    (
        r".*\b(?:sad|lonely|tired|overwhelmed|unhappy|depressed|terrified|nervous|hopeless|scary)\b\s*(.*)",
        [
            "I am sorry to hear that.",
            "That sounds like a heavy feeling to carry.",
            "Can you tell me more about why that feeling surfaces for you?",
            "In what way are you feeling that way?",
        ],
    ),
    (
        r".*\b(?:i feel|i feel like)\b\s*(.*)",
        [
            "In what ways is the belief that {0} based on feelings rather than facts?",
            "What is the actual, objective evidence for and against that feeling?",
            "Do you often feel {0}?",
        ],
    ),
    (
        r".*\b(?:what if|worst|horrible|terrible|disaster)\b\s*(.*)",
        [
            "How might you be confusing something that is possible with something that is likely?",
            "What is the evidence that the worst-case scenario will happen?",
            "In what ways is that thought focusing on just one piece of the story?",
        ],
    ),
    (
        r".*\bmy (mother|mom|father|dad|brother|sister|friend|boyfriend|girlfriend|partner|wife|husband|peer|colleague|son|daughter|boss|coworker)\b\s*(.*)",
        [
            "Who else besides your {0} {1}?",
            "Tell me more about your relationship with your {0}.",
            "How does your relationship with your {0} influence this belief?",
            "Does thinking of your {0} bring any other thoughts to mind?",
        ],
    ),
    (
        r".*\b(?:think|believe)\b\s*(.*)",
        [
            "What is the evidence for and against the thought that {0}?",
            "Is believing that {0} helping you move forward, or is it keeping you stuck?",
            "What is a more balanced way to view that situation?",
        ],
    ),
    (
        r".*\byes\b\s*(.*)",
        ["You seem quite positive.", "Are you sure?", "I understand."],
    ),
    (
        r".*\b(?:perhaps|sure|maybe|idk|i don't know|i guess)\b\s*(.*)",
        ["You do not seem quite certain.", "Where is the hesitation coming from?"],
    ),
    (
        r".*\b(?:you are|you're)\b\s*(.*)",
        [
            "What makes you think I am {0}?",
            "In what ways do you see me as {0}?",
            "Are you projecting thoughts about yourself onto me when you say I am {0}?",
        ],
    ),
    (
        r".*\b(?:help|lost|stuck|confused)\b\s*(.*)",
        [
            "It is completely okay to feel stuck right now. Let's break this down together step by step.",
            "I am here with you. What feels like the hardest part of this thought to look at right now?",
            "When you feel overwhelmed, it can help to look at one small detail. What is one fact about this situation you know for sure?",
        ],
    ),
]

PREFIX_TEMPLATES = [
    "Regarding your belief that {0} — ",
    "Keeping in mind that you feel {0} — ",
    "As we look at the thought {0} — ",
    "Going back to your belief that {0} — ",]

VALIDATING_FALLBACKS = [
    "You are doing a great job opening up... Keep going.",
    "This is a safe space to be open. Feel free to continue.",
    "Thank you for sharing that with me. What else comes to mind as you sit with that thought?",
    "It takes courage to lay that out. Take your time and continue when you are ready.",]


def reflect(text):
    cleaned = re.sub(r"[^\w\s']", "", text.lower()).strip()
    for phrase in sorted(REFLECTIONS, key=len, reverse=True):
        cleaned = re.sub(r"\b" + re.escape(phrase) + r"\b", REFLECTIONS[phrase], cleaned)
    return cleaned


def format_response(template, match, is_rel_rule):
    g1 = re.sub(r"[^\w\s']", "", match.group(1)).strip() if match.group(1) else ""
    g2 = re.sub(r"[^\w\s']", "", match.group(2)).strip() if len(match.groups()) > 1 and match.group(2) else ""

    if is_rel_rule:
        if "{0}" in template and "{1}" in template:
            if g2:
                return template.format(g1, reflect(g2))
            return f"Tell me more about your relationship with your {g1}." if g1 else "Tell me more about that."
        if "{0}" in template:
            return template.format(g1) if g1 else "Tell me more about that relationship."
        return template

    if "{0}" in template:
        target = reflect(g2 if g2 else g1)
        if not target:
            return "Can you say a bit more about what you mean by that?"
        return template.format(target)

    return template


def generate_reply(user_input):
    for pattern, responses in CPT_RULES:
        match = re.search(pattern, user_input, re.IGNORECASE)
        if match:
            is_rel_rule = "mother|mom|father|dad|brother|sister|friend|boyfriend|girlfriend|partner|wife|husband|peer|colleague|son|daughter|boss|coworker" in pattern
            return format_response(random.choice(responses), match, is_rel_rule)

    affirmation = random.choice(VALIDATING_FALLBACKS)
    reflected = reflect(user_input)
    if reflected and random.choice([True, False]):
        return f"I hear you: '{reflected}'. {affirmation}"
    return affirmation


def save_summary(stuck_point, reflected_stuck, log):
    filename = f"cpt_summary_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        f.write("CPT-ELIZA SESSION SUMMARY\n")
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"Stuck Point: {stuck_point}\n")
        f.write(f"Reflected Belief: {reflected_stuck}\n\n")
        f.write("CONVERSATION\n")
        for line in log:
            f.write(line + "\n")
    print(f"\nSaved printable summary to: {filename}")
    return filename


def run_cpt_eliza():
    log = []

    def say(msg):
        full = f"CPT-ELIZA: {msg}"
        print(full)
        log.append(full)

    say("Welcome. State the main Stuck Point or belief you would like to challenge today from your ABC Worksheets this past week.")
    stuck_point = input("Patient: ").strip()
    if not stuck_point or stuck_point.lower() == "quit":
        say("Session ended. Have a great day!")
        return

    log.append(f"Patient: {stuck_point}")
    reflected_stuck_point = reflect(stuck_point)
    total_questions = len(WORKSHEET_QUESTIONS)
    question_index = 0
    turn_count = 0

    print()
    say(f"Thank you. We will systematically evaluate the belief: '{reflected_stuck_point}'.")
    print()
    say(f"[Question 1/{total_questions}] Regarding your belief that '{reflected_stuck_point}' — {WORKSHEET_QUESTIONS[question_index]}")

    while question_index < total_questions:
        user_input = input("Patient: ").strip()
        if not user_input:
            continue

        log.append(f"Patient: {user_input}")

        if user_input.lower() == "quit":
            say("Session paused.")
            break

        turn_count += 1
        response = None

        is_next_command = re.search(r"\b(next|move on|done|ready|continue)\b", user_input, re.IGNORECASE)
        if is_next_command and len(user_input.split()) <= 4:
            question_index += 1
            if question_index < total_questions:
                response = f"[Question {question_index + 1}/{total_questions}] {WORKSHEET_QUESTIONS[question_index]}"
            else:
                print()
                say(f"Excellent work. You completed all {total_questions} questions on the Challenging Questions Worksheet for this Stuck Point!")
                break

        if not response:
            response = generate_reply(user_input)

        if turn_count % 3 == 0:
            prefix = random.choice(PREFIX_TEMPLATES).format(reflected_stuck_point)
            response = f"{prefix}{response}"

        say(response)

    save_summary(stuck_point, reflected_stuck_point, log)
