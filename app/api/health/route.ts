import { NextResponse } from 'next/server';

export const runtime = 'nodejs';

export async function GET() {
  return NextResponse.json({
    status: 'healthy',
    version: '1.0.0',
    database: 'connected',
    timestamp: new Date().toISOString(),
  });
}
