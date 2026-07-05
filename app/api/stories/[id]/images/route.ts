import { NextRequest, NextResponse } from 'next/server';
import { getDb } from '@/lib/database';
import * as cheerio from 'cheerio';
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

  const cachePath = path.join(imagesDir, `story_${storyId}_images.json`);
  if (fs.existsSync(cachePath)) {
    const data = fs.readFileSync(cachePath, 'utf-8');
    return NextResponse.json(JSON.parse(data));
  }

  const db = getDb();
  const row = db.prepare('SELECT * FROM stories WHERE id = ?').get(storyId) as Record<string, unknown> | undefined;
  if (!row) {
    return NextResponse.json({ error: 'Story not found' }, { status: 404 });
  }

  const sourceUrl = row.source_url as string;
  if (!sourceUrl) {
    return NextResponse.json([]);
  }

  const images: Array<{ url: string; source: string; index: number }> = [];
  const seen = new Set<string>();

  function normUrl(u: string): string {
    try {
      const p = new URL(u);
      const parts = p.pathname.split('/');
      const base = parts.slice(0, -1).join('/');
      return `${p.protocol}//${p.hostname}${base}`;
    } catch {
      return u;
    }
  }

  try {
    const resp = await fetch(sourceUrl, {
      headers: { 'User-Agent': 'Mozilla/5.0' },
      signal: AbortSignal.timeout(15000),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const html = await resp.text();
    const $ = cheerio.load(html);

    $('meta[property="og:image"], meta[name="twitter:image"], meta[property="og:image:secure_url"]').each((_, el) => {
      const url = $(el).attr('content');
      if (url && !seen.has(normUrl(url))) {
        seen.add(normUrl(url));
        images.push({ url, source: 'meta', index: images.length });
      }
    });

    $('img').each((_, el) => {
      const src = $(el).attr('src') || $(el).attr('data-src') || '';
      if (!src || !src.startsWith('http')) return;

      const w = parseInt($(el).attr('width') || '0', 10);
      const h = parseInt($(el).attr('height') || '0', 10);
      const skipSmall = (w < 200 || h < 200) && w > 0 && h > 0;
      const srcLower = src.toLowerCase();
      const skipIcon = ['logo', 'icon', 'avatar', 'banner', 'sprite', 'pixel', 'thumb'].some(x => srcLower.includes(x));

      if (skipSmall || skipIcon) return;

      const key = normUrl(src);
      if (!seen.has(key)) {
        seen.add(key);
        images.push({ url: src, source: 'img', index: images.length });
      }
    });

    const storyImageUrl = row.image_url as string;
    if (storyImageUrl) {
      const key = normUrl(storyImageUrl);
      if (!seen.has(key)) {
        images.unshift({ url: storyImageUrl, source: 'rss', index: 0 });
        images.forEach((img, i) => { img.index = i; });
      }
    }

    while (images.length > 15) images.pop();
    images.forEach((img, i) => { img.index = i; });
  } catch (e) {
    console.log(`  [Images] Failed to fetch images for story ${storyId}: ${e}`);
    if (row.image_url) {
      return NextResponse.json([{ url: row.image_url, source: 'rss', index: 0 }]);
    }
    return NextResponse.json([]);
  }

  fs.mkdirSync(imagesDir, { recursive: true });
  fs.writeFileSync(cachePath, JSON.stringify(images, null, 2), 'utf-8');
  return NextResponse.json(images);
}
