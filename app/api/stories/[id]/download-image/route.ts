import { NextRequest, NextResponse } from 'next/server';
import { getDb } from '@/lib/database';
import fs from 'fs';
import path from 'path';

export const runtime = 'nodejs';

const imagesDir = path.resolve(process.cwd(), 'public', 'images');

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

  const imgUrl = row.image_url as string;
  if (!imgUrl) {
    return NextResponse.json({ error: 'No image URL for this story' }, { status: 404 });
  }

  const ext = path.extname(imgUrl.split('?')[0]) || '.jpg';
  const localPath = path.join(imagesDir, `story_${storyId}_source${ext}`);

  if (!fs.existsSync(localPath)) {
    try {
      const resp = await fetch(imgUrl, { signal: AbortSignal.timeout(30000) });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const buffer = Buffer.from(await resp.arrayBuffer());
      fs.mkdirSync(imagesDir, { recursive: true });
      fs.writeFileSync(localPath, buffer);
    } catch (e) {
      return NextResponse.json({ error: `Failed to download image: ${e}` }, { status: 502 });
    }
  }

  return NextResponse.json({
    url: `/images/story_${storyId}_source${ext}`,
    story_id: storyId,
  });
}
