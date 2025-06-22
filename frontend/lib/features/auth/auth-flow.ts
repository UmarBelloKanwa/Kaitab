import { cookies } from "next/headers";
import { jwtVerify } from "jose";

const JWT_SECRET_KEY = new TextEncoder().encode(process.env.JWT_SECRET_KEY!);
const ALGORITHM = process.env.ALGORITHM!;

export async function getAuthFow() {
  const cookieStore = await cookies(); // no need to await, cookies() is synchronous
  const cookie = cookieStore.get("auth_flow")?.value;
  if (!cookie) return null;

  try {
    const { payload } = await jwtVerify(cookie, JWT_SECRET_KEY, { algorithms: [ALGORITHM] });
    return JSON.parse(JSON.stringify(payload)); // your session object
  } catch (err) {
    return null;
  }
}
