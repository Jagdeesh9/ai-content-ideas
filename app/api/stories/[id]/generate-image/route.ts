import { NextRequest, NextResponse } from 'next/server';
import { getDb } from '@/lib/database';
import { generateStoryImage } from '@/lib/image-gen';

export const runtime = 'nodejs';

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const storyId = parseInt(id, 10);

  const db = getDb();
  const row = db.prepare('SELECT * FROM stories WHERE id = ?').get(storyId) as Record<string, unknown> | undefined;
  if (!row) {
    return NextResponse.json({ error: 'Story not found' }, { status: 404 });
  }

  const prompt = await generateStoryImage(storyId, row);
  if (!prompt) {
    return NextResponse.json({ error: 'Prompt generation failed' }, { status: 500 });
  }

  return NextResponse.json({ prompt, story_id: storyId });
}
