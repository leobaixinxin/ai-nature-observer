import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { getCurrentUser, User } from "./api-client";

export async function requireServerUser(): Promise<{ cookieHeader: string; user: User }> {
  const cookieHeader = cookies().toString();
  const user = await getCurrentUser(cookieHeader);
  if (user === null) redirect("/login");
  return { cookieHeader, user };
}
