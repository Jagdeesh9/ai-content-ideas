import { NextResponse } from 'next/server';
import { getLatestReport } from '@/lib/database';

export const runtime = 'nodejs';

export async function GET() {
  const report = getLatestReport();
  if (!report) {
    return NextResponse.json({ error: 'No report found' }, { status: 404 });
  }
  return NextResponse.json(report);
}
