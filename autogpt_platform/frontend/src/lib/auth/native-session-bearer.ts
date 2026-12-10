import { bearer } from "better-auth/plugins";
import type { BetterAuthPlugin } from "better-auth";

const BROWSER_HEADERS = [
  "origin",
  "cookie",
  "sec-fetch-mode",
  "sec-fetch-site",
  "sec-fetch-dest",
  "sec-fetch-user",
];

/** A request from the installed app: its marker, and nothing a browser adds. */
export function isNativeRequest(headers: Headers | null | undefined) {
  return Boolean(
    headers?.get("X-AutoGPT-Native") === "1" &&
      !BROWSER_HEADERS.some((header) => headers.has(header)),
  );
}

export function nativeSessionBearer(allowWorkspaceAccessCookie = false) {
  const plugin = bearer({ requireSignature: true });
  return {
    ...plugin,
    async onRequest(request) {
      if (
        !allowWorkspaceAccessCookie ||
        request.headers.get("X-AutoGPT-Native") !== "1"
      )
        return;
      if (
        [
          "origin",
          "sec-fetch-mode",
          "sec-fetch-site",
          "sec-fetch-dest",
          "sec-fetch-user",
        ].some((name) => request.headers.has(name))
      )
        return;
      const cookie = request.headers.get("cookie");
      if (!cookie || !/^CF_Authorization=[^;\s]+$/.test(cookie.trim())) return;
      const headers = new Headers(request.headers);
      headers.delete("cookie");
      return { request: new Request(request, { headers }) };
    },
    hooks: {
      ...plugin.hooks,
      after: plugin.hooks.after.map((hook) => ({
        ...hook,
        matcher(context: Parameters<typeof hook.matcher>[0]) {
          return (
            isNativeRequest(context.request?.headers ?? context.headers) &&
            hook.matcher(context)
          );
        },
      })),
    },
  } satisfies BetterAuthPlugin;
}
