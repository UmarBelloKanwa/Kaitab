import { cookies } from 'next/headers';
import { NextRequest, NextResponse } from 'next/server';

export async function POST(request: NextRequest) {
    const { contact } = await request.json();

    const cookieStore = await cookies()
    cookieStore.set('contact', contact, {
        path: '/',
        maxAge: 60 * 60 * 24 * 7, // 7 days
        httpOnly: process.env.NODE_ENV === 'production',
        secure: process.env.NODE_ENV === 'production',
    });

    return NextResponse.json({ success: true });
}

/*
export async function GET() {
    const cookieStore = await cookies();
    const contact = cookieStore.get('contact')?.value;
    return NextResponse.json({ contact: contact ?? null });
}
*/