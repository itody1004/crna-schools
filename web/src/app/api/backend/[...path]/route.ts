import { NextRequest } from "next/server";

const API_BASE =
  process.env.INTERNAL_API_BASE_URL ||
  "http://127.0.0.1:8000";

const FORWARDED_REQUEST_HEADERS = [
  "accept",
  "content-type",
  "authorization",
];

const BLOCKED_RESPONSE_HEADERS = new Set([
  "content-encoding",
  "content-length",
  "connection",
  "keep-alive",
  "transfer-encoding",
]);

function buildBackendUrl(request: NextRequest, path: string[]): string {
  const pathname = path.join("/");
  const url = new URL(`${API_BASE.replace(/\/$/, "")}/${pathname}`);
  url.search = request.nextUrl.search;
  return url.toString();
}

function buildForwardHeaders(request: NextRequest): Headers {
  const headers = new Headers();
  for (const name of FORWARDED_REQUEST_HEADERS) {
    const value = request.headers.get(name);
    if (value) {
      headers.set(name, value);
    }
  }
  return headers;
}

async function forward(request: NextRequest, path: string[]): Promise<Response> {
  const method = request.method.toUpperCase();
  const init: RequestInit = {
    method,
    headers: buildForwardHeaders(request),
    cache: "no-store",
  };

  if (!["GET", "HEAD"].includes(method)) {
    init.body = await request.arrayBuffer();
  }

  const upstream = await fetch(buildBackendUrl(request, path), init);
  const responseHeaders = new Headers();
  upstream.headers.forEach((value, key) => {
    if (!BLOCKED_RESPONSE_HEADERS.has(key.toLowerCase())) {
      responseHeaders.set(key, value);
    }
  });

  return new Response(await upstream.arrayBuffer(), {
    status: upstream.status,
    statusText: upstream.statusText,
    headers: responseHeaders,
  });
}

type RouteContext = {
  params: Promise<{ path: string[] }>;
};

export async function GET(request: NextRequest, context: RouteContext): Promise<Response> {
  return forward(request, (await context.params).path);
}

export async function POST(request: NextRequest, context: RouteContext): Promise<Response> {
  return forward(request, (await context.params).path);
}

export async function PUT(request: NextRequest, context: RouteContext): Promise<Response> {
  return forward(request, (await context.params).path);
}

export async function PATCH(request: NextRequest, context: RouteContext): Promise<Response> {
  return forward(request, (await context.params).path);
}

export async function DELETE(request: NextRequest, context: RouteContext): Promise<Response> {
  return forward(request, (await context.params).path);
}
