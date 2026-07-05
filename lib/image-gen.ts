import fs from 'fs';
import path from 'path';

const OUTPUT_DIR = path.resolve(process.cwd(), 'public', 'images');

function nz(v: unknown): string {
  return String(v || '');
}

const sportScenes: Record<string, string> = {
  Cricket: 'a cricket stadium packed with fans, a batsman playing a powerful shot on a dusty pitch, intense fielders diving',
  Football: 'a floodlit football stadium, dramatic goal celebration or last-minute tackle, massive crowd roar',
  Tennis: 'a tennis player mid-serve or dive on clay/grass, umpire chair in background, packed stadium',
  F1: 'an F1 car taking a sharp corner at speed, sparks flying, pit lane chaos, checkered flag atmosphere',
  Basketball: 'a basketball player mid-dunk under arena lights, crowd on feet, scoreboard tension',
  Ufc: 'octagon cage, two fighters in intense clinch, sweat flying, dramatic arena lighting',
  Esports: 'gaming PC setup with RGB lights, tournament stage with massive screens, crowd silhouettes',
  Boxing: 'boxing ring, two fighters trading punches, ropes and corner men, bright ring lights',
  Rugby: 'a rugby scrum or try being scored, muddy pitch, stadium atmosphere',
  Golf: 'golf course at golden hour, player mid-swing, leaderboard tension',
  Mma: 'octagon cage, fighters grappling, dramatic lighting, crowd in darkness',
  Motogp: 'motorcycle leaning into a turn at high speed, knee down, racetrack blur, team pit board visible',
  Nfl: 'american football stadium, quarterback throwing under pressure, endzone catch drama',
  Mlb: 'baseball stadium night game, pitcher mid-windup, batter ready, stadium lights',
};

export function generatePrompt(story: Record<string, unknown>): string {
  const sport = nz(story.sport).charAt(0).toUpperCase() + nz(story.sport).slice(1);
  const headline = nz(story.title);
  const summary = nz(story.summary).slice(0, 500);
  const tournament = nz(story.tournament);
  const teams = nz(story.teams);
  const players = nz(story.players);
  const analysis = nz(story.ai_analysis).slice(0, 500);
  const caption = nz(story.caption_suggestion).slice(0, 300);
  const hashtags = nz(story.hashtags);

  const contextParts: string[] = [];

  contextParts.push(`SPORT: ${sport}`);

  if (tournament) {
    contextParts.push(`TOURNAMENT / CHAMPIONSHIP: ${tournament}`);
    contextParts.push(`STAGE: This story is from the ongoing "${tournament}" tournament. Mention the championship name and stage (group stage, knockout, semi-final, final, etc.) so DALL-E can create imagery that fits the specific competition.`);
  }

  if (teams) contextParts.push(`TEAMS INVOLVED: ${teams}`);
  if (players) contextParts.push(`KEY PLAYERS: ${players}`);

  contextParts.push(`
MATCH CONTEXT / WHAT HAPPENED:
${headline}

DETAILED STORY:
${summary}

WHY THIS IS VIRAL (AI Analysis):
${analysis}
`);

  if (caption || hashtags) {
    contextParts.push('SOCIAL MEDIA DIRECTION:');
    if (caption) contextParts.push(`Suggested Caption: ${caption}`);
    if (hashtags) contextParts.push(`Hashtags: ${hashtags}`);
  }

  const scene = sportScenes[sport] || `${sport} action scene with athletes competing`;

  const visualBrief = [
    'CINEMATIC DESCRIPTION:',
    `Create a hyper-realistic 9:16 vertical Instagram image capturing the exact moment described in the story above.`,
    '',
    `Primary Subject: The defining athlete or moment from "${headline}". Focus on the key person/play.`,
    `Background: ${scene} - cinematic lighting, shallow depth of field, dramatic shadows, golden hour or floodlit stadium look.`,
    `Mood: High-emotion, tense, victorious or dramatic depending on the story's tone.`,
    `Photography Style: Sports photojournalism - Canon/Nikon pro sports camera, 70-200mm f/2.8 lens, fast shutter, ISO adapted for lighting.`,
    `Lighting: Dramatic side-lighting or backlighting to create depth. Lens flare optional for epic feel.`,
    `Color Grade: Rich, contrasty, slightly desaturated tones with the team's primary color as an accent. Moody but vibrant.`,
  ].join('\n');

  const snippet = summary.slice(0, 120).trim();
  let desc = snippet;
  if (tournament) desc += ' • ' + tournament;

  const lines = [
    '=== COMPLETE SPORTS STORY BRIEF FOR IMAGE GENERATION ===',
    '',
    ...contextParts,
    '',
    visualBrief,
    '',
    '=== TEXT OVERLAY INSTRUCTIONS ===',
    'CRITICAL: You MUST render TWO lines of text on the image. This is NOT optional.',
    '',
    `**Line 1 - Headline (BIG, bold, one line):**`,
    `Text: "${headline}"`,
    '- Position: centered, roughly 60-65% from top of image',
    '- Font: Extra bold sans-serif (Impact/Anton/Helvetica Black), pure WHITE (#FFFFFF)',
    '- Size: approximately 40-52px on a 1080x1920 canvas',
    '- All caps or title case as appropriate',
    '- Subtle black drop shadow (2-3px offset, 15-20% opacity) for readability',
    '',
    '**Line 2 - Description (smaller, one line):**',
    `Text: "${desc}"`,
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
    `Line 1 (large bold white): "${headline}"`,
    `Line 2 (smaller white):    "${desc}"`,
    'The photo above should capture the most visually dramatic moment from this story.',
  ];

  return lines.join('\n');
}

export async function generateStoryImage(storyId: number, story: Record<string, unknown>): Promise<string | null> {
  const prompt = generatePrompt(story);

  fs.mkdirSync(OUTPUT_DIR, { recursive: true });

  const promptPath = path.join(OUTPUT_DIR, `story_${storyId}_prompt.txt`);
  fs.writeFileSync(promptPath, prompt, 'utf-8');

  const dataPath = path.join(OUTPUT_DIR, `story_${storyId}_raw.json`);
  fs.writeFileSync(dataPath, JSON.stringify({
    story_id: storyId,
    headline: story.title,
    sport: story.sport,
    tournament: story.tournament,
    teams: story.teams,
    players: story.players,
    summary: story.summary,
    prompt,
  }, null, 2), 'utf-8');

  console.log(`  [ImageGen] Saved enhanced prompt for story ${storyId}`);
  return prompt;
}
