import { NextResponse } from "next/server";
import { verifyLogin } from "@/lib/auth";

export async function POST(request) {
  const body = await request.json();
  const { username, password } = body;

  const user = verifyLogin(username, password);

  if (!user) {
    return NextResponse.json(
      { success: false, message: "Invalid username or password" },
      { status: 401 }
    );
  }

  return NextResponse.json({
    success: true,
    user,
  });
}