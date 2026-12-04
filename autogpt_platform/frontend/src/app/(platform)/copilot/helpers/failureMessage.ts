/**
 * Runs `run`, returning null when it succeeds or the message of the error it
 * threw. The React Compiler can't compile a try/finally, so a submit handler
 * in a compiled component calls this and clears its "submitting" flag after
 * it returns instead of in a finally block.
 */
export async function failureMessage(
  run: () => unknown,
  fallback: string,
): Promise<string | null> {
  try {
    await run();
    return null;
  } catch (error) {
    return error instanceof Error ? error.message : fallback;
  }
}
