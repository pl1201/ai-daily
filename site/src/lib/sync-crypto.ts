// Mã hóa bản sao lưu trước khi tải lên Gist (ADR-0008): PBKDF2-SHA256 -> AES-GCM-256, tất cả bằng Web Crypto.
// Gist "bí mật" chỉ là không liệt kê công khai; ai có link vẫn đọc được, nên nội dung phải được mã hóa.
const enc = new TextEncoder();
const dec = new TextDecoder();

export const ITERATIONS = 310_000;
const MAX_ITERATIONS = 2_000_000; // chặn file giả mạo bắt trình duyệt tính vô tận
export const MIN_PASSPHRASE = 8;

function b64(bytes: Uint8Array): string {
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}
const unb64 = (s: string): Uint8Array => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

async function key(passphrase: string, salt: Uint8Array, iterations: number): Promise<CryptoKey> {
  const base = await crypto.subtle.importKey("raw", enc.encode(passphrase), "PBKDF2", false, ["deriveKey"]);
  return crypto.subtle.deriveKey({ name: "PBKDF2", hash: "SHA-256", salt, iterations }, base, { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
}

export interface Blob {
  app: "ai-daily-sync";
  v: 1;
  kdf: "PBKDF2-SHA256";
  iter: number;
  salt: string;
  iv: string;
  ct: string;
}

export async function encrypt(plain: string, passphrase: string, iterations = ITERATIONS): Promise<string> {
  if (passphrase.length < MIN_PASSPHRASE) throw new Error(`Cụm mật khẩu cần ít nhất ${MIN_PASSPHRASE} ký tự.`);
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await key(passphrase, salt, iterations), enc.encode(plain)));
  const blob: Blob = { app: "ai-daily-sync", v: 1, kdf: "PBKDF2-SHA256", iter: iterations, salt: b64(salt), iv: b64(iv), ct: b64(ct) };
  return JSON.stringify(blob);
}

export class DecryptError extends Error {}

export async function decrypt(text: string, passphrase: string): Promise<string> {
  let blob: Blob;
  try {
    blob = JSON.parse(text);
  } catch {
    throw new DecryptError("Nội dung trên Gist không phải bản sao lưu của ứng dụng này.");
  }
  if (blob?.app !== "ai-daily-sync" || blob.v !== 1 || typeof blob.ct !== "string") throw new DecryptError("Nội dung trên Gist không phải bản sao lưu của ứng dụng này.");
  if (!Number.isInteger(blob.iter) || blob.iter < 1 || blob.iter > MAX_ITERATIONS) throw new DecryptError("Bản sao lưu có tham số mã hóa không hợp lệ.");
  try {
    const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: unb64(blob.iv) }, await key(passphrase, unb64(blob.salt), blob.iter), unb64(blob.ct));
    return dec.decode(plain);
  } catch {
    throw new DecryptError("Sai cụm mật khẩu, hoặc bản sao lưu đã hỏng.");
  }
}
