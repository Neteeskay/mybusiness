import type { EventStatus } from "@/lib/types";

export const eventStatusLabels: Record<EventStatus, string> = {
  draft: "Черновик",
  active: "Активно",
  finished: "Завершено",
  archived: "В архиве",
};

export const eventStatusOptions: EventStatus[] = ["draft", "active", "finished", "archived"];
