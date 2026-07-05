import { NextResponse } from 'next/server';
import { getSports } from '@/lib/database';

export const runtime = 'nodejs';

export async function GET() {
  const sports = getSports();
  return NextResponse.json(sports);
}
