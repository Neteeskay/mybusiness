import { apiFetch } from "@/lib/api";

type UploadResponse = {
  url: string;
};

export async function uploadAdminImage(file: File, token: string): Promise<string> {
  const body = new FormData();
  body.append("file", file);

  const response = await apiFetch<UploadResponse>("/uploads/image", {
    method: "POST",
    token,
    json: false,
    body,
  });

  return response.url;
}
