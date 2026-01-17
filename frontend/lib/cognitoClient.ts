/**
 * Optional Cognito helpers (not used by default).
 * When you enable Cognito Hosted UI, store tokens in localStorage
 * and attach Authorization headers in useApi.ts.
 */

export function getIdToken(): string | null {
  try {
    return localStorage.getItem("id_token");
  } catch {
    return null;
  }
}
