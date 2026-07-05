import { NextResponse } from 'next/server';

export const runtime = 'nodejs';
export const maxDuration = 120;

export async function POST() {
  try {
    const { runPipeline } = await import('@/lib/agent');
    const stories = await runPipeline();
    return NextResponse.json({ status: 'ok', stories_analyzed: stories.length });
  } catch (e) {
    const message = e instanceof Error ? e.message : String(e);
    return NextResponse.json({ error: `Pipeline failed: ${message}` }, { status: 500 });
  }
}
