// app/api/cron/ping/route.ts
export async function GET() {
    try {
        const res = await fetch(`${process.env.BACKEND_URL}/health`);
        if (!res.ok) {
            return new Response("Health check failed", { status: 502 });
        }
        return new Response("Ping sent!");
    } catch (err) {
        return new Response("Ping error", { status: 500 });
    }
}
