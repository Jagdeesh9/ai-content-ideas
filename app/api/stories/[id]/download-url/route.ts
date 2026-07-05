import { NextRequest, NextResponse } from 'next/server';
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
  const url = searchParams.get('url') || '';

  const safeName = url.split('/').pop()?.slice(0, 40).replace(/[^a-zA-Z0-9._-]/g, '_') || 'image.jpg';
  const localPath = path.join(imagesDir, `story_${storyId}_${safeName}`);

  if (!fs.existsSync(localPath)) {
    try {
      const resp = await fetch(url, { signal: AbortSignal.timeout(30000) });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const buffer = Buffer.from(await resp.arrayBuffer());
      fs.mkdirSync(imagesDir, { recursive: true });
      fs.writeFileSync(localPath, buffer);
    } catch (e) {
      return NextResponse.json({ error: `Failed: ${e}` }, { status: 502 });
    }
  }

  return NextResponse.json({ url: `/images/story_${storyId}_${safeName}` });
}
