import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const PUBLIC_PATHS = ["/login", "/register", "/forgot-password"];

const ROLE_ROUTE_ACCESS: Record<string, string[]> = {
  admin: ["/admin", "/mentor", "/trainee", "/dashboard", "/chat", "/profile", "/settings"],
  mentor: ["/mentor", "/trainee", "/dashboard", "/chat", "/profile", "/settings"],
  trainee: ["/trainee", "/dashboard", "/chat", "/profile", "/settings"],
};

function getRoleDashboard(role: string): string {
  switch (role) {
    case "admin":
      return "/admin";
    case "mentor":
      return "/mentor";
    case "trainee":
    default:
      return "/trainee";
  }
}

function canAccessRoute(role: string, pathname: string): boolean {
  const allowedPaths = ROLE_ROUTE_ACCESS[role] || ROLE_ROUTE_ACCESS.trainee;
  return allowedPaths.some((path) => pathname.startsWith(path));
}

function isProtectedRoute(pathname: string): boolean {
  const protectedPrefixes = ["/admin", "/mentor", "/trainee", "/dashboard", "/chat", "/profile", "/settings"];
  return protectedPrefixes.some((prefix) => pathname.startsWith(prefix));
}

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Allow public paths
  if (PUBLIC_PATHS.some((path) => pathname.startsWith(path))) {
    return NextResponse.next();
  }

  // Allow static files and API routes
  if (
    pathname.startsWith("/_next") ||
    pathname.startsWith("/api") ||
    pathname.includes(".")
  ) {
    return NextResponse.next();
  }

  // Allow root path - will redirect based on auth state client-side
  if (pathname === "/") {
    return NextResponse.next();
  }

  // Check if this is a protected route
  if (!isProtectedRoute(pathname)) {
    return NextResponse.next();
  }

  // Check for auth cookie
  const authActive = request.cookies.get("auth_active")?.value;
  const authRole = request.cookies.get("auth_role")?.value;

  // No auth cookie = redirect to login
  if (!authActive || authActive !== "1") {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("redirect", pathname);
    return NextResponse.redirect(loginUrl);
  }

  // Validate role-based access
  const role = authRole || "trainee";

  if (!canAccessRoute(role, pathname)) {
    // Redirect to user's appropriate dashboard
    const dashboard = getRoleDashboard(role);
    return NextResponse.redirect(new URL(dashboard, request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
