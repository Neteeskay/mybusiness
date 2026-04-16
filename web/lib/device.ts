import { nanoid } from "nanoid";

const KEY = "device-fingerprint";

export function getDeviceFingerprint(): string {
  if (typeof window === "undefined") {
    return "server";
  }
  const existing = window.localStorage.getItem(KEY);
  if (existing) {
    return existing;
  }
  const value = nanoid();
  window.localStorage.setItem(KEY, value);
  return value;
}
