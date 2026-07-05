"""
Image Prompt Generator for Instagram Stories (9:16)
Generates a detailed ChatGPT-pasteable prompt with full championship/match context.
"""

import os
import json

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def generate_prompt(story: dict) -> str:
    """Build a ChatGPT-pasteable prompt for a 9:16 Instagram image with complete context."""

    def nz(v):
        return v or ""

    sport = nz(story.get("sport")).title()
    headline = nz(story.get("title"))
    summary = nz(story.get("summary"))[:500]
    tournament = nz(story.get("tournament"))
    teams = nz(story.get("teams"))
    players = nz(story.get("players"))
    analysis = nz(story.get("ai_analysis"))[:500]
    caption = nz(story.get("caption_suggestion"))[:300]
    hashtags = nz(story.get("hashtags"))

    context_parts = []

    context_parts.append(f"SPORT: {sport}")

    if tournament:
        context_parts.append(f"TOURNAMENT / CHAMPIONSHIP: {tournament}")
        context_parts.append(f'STAGE: This story is from the ongoing "{tournament}" tournament. Mention the championship name and stage (group stage, knockout, semi-final, final, etc.) so DALL-E can create imagery that fits the specific competition.')

    if teams:
        context_parts.append(f"TEAMS INVOLVED: {teams}")

    if players:
        context_parts.append(f"KEY PLAYERS: {players}")

    context_parts.append(f"""
MATCH CONTEXT / WHAT HAPPENED:
{headline}

DETAILED STORY:
{summary}

WHY THIS IS VIRAL (AI Analysis):
{analysis}
""")

    if caption or hashtags:
        context_parts.append("SOCIAL MEDIA DIRECTION:")
        if caption:
            context_parts.append(f"Suggested Caption: {caption}")
        if hashtags:
            context_parts.append(f"Hashtags: {hashtags}")

    sport_scenes = {
        "Cricket": "a cricket stadium packed with fans, a batsman playing a powerful shot on a dusty pitch, intense fielders diving",
        "Football": "a floodlit football stadium, dramatic goal celebration or last-minute tackle, massive crowd roar",
        "Tennis": "a tennis player mid-serve or dive on clay/grass, umpire chair in background, packed stadium",
        "F1": "an F1 car taking a sharp corner at speed, sparks flying, pit lane chaos, checkered flag atmosphere",
        "Basketball": "a basketball player mid-dunk under arena lights, crowd on feet, scoreboard tension",
        "Ufc": "octagon cage, two fighters in intense clinch, sweat flying, dramatic arena lighting",
        "Esports": "gaming PC setup with RGB lights, tournament stage with massive screens, crowd silhouettes",
        "Boxing": "boxing ring, two fighters trading punches, ropes and corner men, bright ring lights",
        "Rugby": "a rugby scrum or try being scored, muddy pitch, stadium atmosphere",
        "Golf": "golf course at golden hour, player mid-swing, leaderboard tension",
        "Mma": "octagon cage, fighters grappling, dramatic lighting, crowd in darkness",
        "Motogp": "motorcycle leaning into a turn at high speed, knee down, racetrack blur, team pit board visible",
        "Nfl": "american football stadium, quarterback throwing under pressure, endzone catch drama",
        "Mlb": "baseball stadium night game, pitcher mid-windup, batter ready, stadium lights",
    }
    scene = sport_scenes.get(sport, f"{sport} action scene with athletes competing")

    visual_brief = (
        'CINEMATIC DESCRIPTION:\n'
        f'Create a hyper-realistic 9:16 vertical Instagram image capturing the exact moment described in the story above.\n\n'
        f'Primary Subject: The defining athlete or moment from "{headline}". Focus on the key person/play.\n'
        f'Background: {scene} - cinematic lighting, shallow depth of field, dramatic shadows, golden hour or floodlit stadium look.\n'
        f'Mood: High-emotion, tense, victorious or dramatic depending on the story\'s tone.\n'
        f'Photography Style: Sports photojournalism - Canon/Nikon pro sports camera, 70-200mm f/2.8 lens, fast shutter, ISO adapted for lighting.\n'
        f'Lighting: Dramatic side-lighting or backlighting to create depth. Lens flare optional for epic feel.\n'
        f'Color Grade: Rich, contrasty, slightly desaturated tones with the team\'s primary color as an accent. Moody but vibrant.'
    )

    snippet = summary[:120].strip()
    desc = snippet
    if tournament:
        desc += ' \u2022 ' + tournament

    lines = [
        '=== COMPLETE SPORTS STORY BRIEF FOR IMAGE GENERATION ===',
        '',
    ] + context_parts + [
        '',
        visual_brief,
        '',
        '=== TEXT OVERLAY INSTRUCTIONS ===',
        'CRITICAL: You MUST render TWO lines of text on the image. This is NOT optional.',
        '',
        f'**Line 1 - Headline (BIG, bold, one line):**',
        f'Text: "{headline}"',
        '- Position: centered, roughly 60-65% from top of image',
        '- Font: Extra bold sans-serif (Impact/Anton/Helvetica Black), pure WHITE (#FFFFFF)',
        '- Size: approximately 40-52px on a 1080x1920 canvas',
        '- All caps or title case as appropriate',
        '- Subtle black drop shadow (2-3px offset, 15-20% opacity) for readability',
        '',
        '**Line 2 - Description (smaller, one line):**',
        f'Text: "{desc}"',
        '- Position: directly below the headline (~8-10% of canvas height gap)',
        '- Font: Regular weight sans-serif, pure WHITE (#FFFFFF)',
        '- Size: approximately 18-22px on a 1080x1920 canvas',
        '- Slightly lower opacity (80%) or smaller weight to distinguish from headline',
        '- Same drop shadow as headline',
        '',
        '**Background for text:**',
        '- Create a dark gradient overlay at the bottom of the image (black, 60-70% opacity)',
        '- The gradient should fade in from transparent at ~50% height to solid dark at ~65% height',
        '- The text sits within this dark zone - DO NOT cover the main subject',
        '',
        '**Formatting rules:**',
        '- Headline is ONE LINE ONLY - no wrapping, truncate if needed',
        '- Description is ONE LINE ONLY - sport context or key detail',
        '- Text must be FULLY READABLE against the background',
        '- Professional sports news aesthetic - clean, bold, modern',
        '',
        '=== TECHNICAL REQUIREMENTS ===',
        '- Aspect Ratio: 9:16 vertical (1080 x 1920 pixels) - Instagram Reel / Story format',
        '- Output as a single high-resolution photographic image (not a collage or graphic design)',
        '- Realistic photographic style - NOT illustration, NOT 3D render, NOT cartoon',
        '',
        '=== OUTPUT INSTRUCTION ===',
        'Generate ONE 9:16 vertical image. The bottom half must have a dark gradient overlay with:',
        f'Line 1 (large bold white): "{headline}"',
        f'Line 2 (smaller white):    "{desc}"',
        'The photo above should capture the most visually dramatic moment from this story.',
    ]
    output = '\n'.join(lines)

    return output


async def generate_story_image(story_id: int, story: dict) -> str | None:
    """Generate a prompt for a story and save it. Returns the prompt text."""
    prompt = generate_prompt(story)

    prompt_path = os.path.join(OUTPUT_DIR, f"story_{story_id}_prompt.txt")
    with open(prompt_path, "w", encoding="utf-8") as f:
        f.write(prompt)

    data_path = os.path.join(OUTPUT_DIR, f"story_{story_id}_raw.json")
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump({
            "story_id": story_id,
            "headline": story.get("title"),
            "sport": story.get("sport"),
            "tournament": story.get("tournament"),
            "teams": story.get("teams"),
            "players": story.get("players"),
            "summary": story.get("summary"),
            "prompt": prompt,
        }, f, indent=2, ensure_ascii=False)

    print(f"  [ImageGen] Saved enhanced prompt for story {story_id}")
    return prompt
