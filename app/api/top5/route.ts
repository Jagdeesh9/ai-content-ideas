import { NextResponse } from 'next/server';
import { getTop5Stories } from '@/lib/database';

export const runtime = 'nodejs';

export async function GET() {
  const stories = getTop5Stories();
  return NextResponse.json(stories);
}
