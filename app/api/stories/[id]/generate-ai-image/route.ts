import { NextRequest, NextResponse } from 'next/server';
import { getDb } from '@/lib/database';
import { generateStoryImage } from '@/lib/image-gen';
import OpenAI from 'openai';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

const imagesDir = path.resolve(process.cwd(), 'public', 'images');

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const storyId = parseInt(id, 10);
  const { searchParams } = new URL(request.url);
  const refUrl = searchParams.get('ref_url') || '';

  const AI_API_KEY = process.env.AI_API_KEY || '';
  if (!AI_API_KEY) {
    return NextResponse.json({ error: 'AI_API_KEY not set' }, { status: 400 });
  }

  const AI_MODEL = process.env.AI_IMAGE_MODEL || 'google/imagen-3';

  const db = getDb();
  const row = db.prepare('SELECT * FROM stories WHERE id = ?').get(storyId) as Record<string, unknown> | undefined;
  if (!row) {
    return NextResponse.json({ error: 'Story not found' }, { status: 404 });
  }

  const prompt = await generateStoryImage(storyId, row);
  if (!prompt) {
    return NextResponse.json({ error: 'Prompt generation failed' }, { status: 500 });
  }

  // Download reference image
  const refPath = path.join(imagesDir, `story_${storyId}_ref.jpg`);
  try {
    const resp = await fetch(refUrl, { signal: AbortSignal.timeout(30000) });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const buffer = Buffer.from(await resp.arrayBuffer());
    fs.mkdirSync(imagesDir, { recursive: true });
    fs.writeFileSync(refPath, buffer);
  } catch (e) {
    return NextResponse.json({ error: `Failed to download reference image: ${e}` }, { status: 502 });
  }

  // Call Mesh API
  const client = new OpenAI({
    apiKey: AI_API_KEY,
    baseURL: 'https://api.meshapi.ai/v1',
  });

  let resultUrl: string;
  try {
    const resp = await client.images.generate({
      model: AI_MODEL,
      prompt,
      n: 1,
      size: '1024x1536',
      response_format: 'url',
    });
    resultUrl = resp.data?.[0]?.url || '';
    if (!resultUrl) throw new Error('No URL in response');
  } catch (e) {
    return NextResponse.json({ error: `${AI_MODEL} failed: ${e}` }, { status: 502 });
  }

  const outPath = path.join(imagesDir, `story_${storyId}_imagen.png`);
  const rawPath = path.join(imagesDir, `story_${storyId}_imagen_raw.json`);

  if (resultUrl.startsWith('data:')) {
    const b64 = resultUrl.split(',')[1];
    fs.writeFileSync(outPath, Buffer.from(b64, 'base64'));
  } else {
    try {
      const r = await fetch(resultUrl, { signal: AbortSignal.timeout(30000) });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const buffer = Buffer.from(await r.arrayBuffer());
      fs.writeFileSync(outPath, buffer);
    } catch (e) {
      return NextResponse.json({ error: `Failed to save result: ${e}` }, { status: 502 });
    }
  }

  const rawJson = {
    model: AI_MODEL,
    prompt,
    image_size: '1024x1536',
    reference_image: refUrl,
    result_url: `/images/story_${storyId}_imagen.png`,
  };
  fs.writeFileSync(rawPath, JSON.stringify(rawJson, null, 2), 'utf-8');

  return NextResponse.json({
    url: `/images/story_${storyId}_imagen.png`,
    raw_json: `/images/story_${storyId}_imagen_raw.json`,
    story_id: storyId,
  });
}
