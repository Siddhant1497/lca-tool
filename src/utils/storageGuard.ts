/** Set while the page reloads after a cloud pull, so stale in-memory state is never written over the fresh copy. */
export const storageGuard = { frozen: false };
