import { NextRequest, NextResponse } from 'next/server';
import { getAllStories } from '@/lib/database';

export const runtime = 'nodejs';

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const sport = searchParams.get('sport') || '';
  const limit = parseInt(searchParams.get('limit') || '50', 10);
  const stories = getAllStories(undefined, sport || undefined, limit);
  return NextResponse.json(stories);
}
