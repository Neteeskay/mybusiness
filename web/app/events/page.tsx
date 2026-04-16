import Image from "next/image";
import Link from "next/link";

import RealtimeBadge from "@/components/RealtimeBadge";
import Card from "@/components/ui/Card";
import { apiBaseUrl } from "@/lib/api";
import { eventStatusLabels } from "@/lib/status";
import type { Event, Paginated } from "@/lib/types";

const images = [
  "https://images.unsplash.com/photo-1498050108023-c5249f4df085",
  "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee",
  "https://images.unsplash.com/photo-1469474968028-56623f02e42e",
  "https://images.unsplash.com/photo-1496307042754-b4aa456c4a2d",
];

async function getEvents(): Promise<Paginated<Event>> {
  const response = await fetch(`${apiBaseUrl()}/events`, { cache: "no-store" });
  if (!response.ok) {
    return { items: [], page: 1, page_size: 20, total: 0 };
  }
  return response.json();
}

function getEventImage(event: Event, index: number) {
  return typeof event.branding?.image_url === "string"
    ? event.branding.image_url
    : images[index % images.length];
}

export default async function EventsPage() {
  const data = await getEvents();

  return (
    <div className="space-y-8">
      <section className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_260px]">
        <div className="space-y-4">
          <RealtimeBadge label="Онлайн обновления" />
          <h1 className="page-title max-w-3xl">
            Выберите мероприятие и поддержите участников
          </h1>
          <p className="page-copy max-w-2xl">
            Активные голосования, рейтинги и результаты обновляются в реальном времени.
          </p>
        </div>
        <Card className="p-5">
          <p className="eyebrow">Сводка</p>
          <p className="mt-2 text-3xl font-semibold text-text-primary">{data.total}</p>
          <p className="text-sm text-text-secondary">активных и завершённых событий</p>
        </Card>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        {data.items.map((event, index) => {
          const imageUrl = getEventImage(event, index);

          return (
            <Link
              key={event.id}
              href={`/events/${event.id}`}
              className="group block transition-transform duration-200 hover:-translate-y-0.5"
            >
              <Card className="overflow-hidden hover:border-primary/30 hover:shadow-interactive">
                <div className="relative h-44 w-full">
                  <Image
                    src={imageUrl}
                    alt={event.title}
                    fill
                    unoptimized={imageUrl.startsWith("http://localhost") || imageUrl.includes("/uploads/")}
                    className="object-cover"
                    sizes="(max-width: 768px) 100vw, 50vw"
                  />
                </div>
                <div className="p-5">
                  <p className="eyebrow">{eventStatusLabels[event.status]}</p>
                  <h2 className="mt-2 text-xl font-semibold text-text-primary">{event.title}</h2>
                  <p className="mt-2 text-sm leading-6 text-text-secondary">{event.description}</p>
                  <p className="mt-4 text-xs text-text-secondary">
                    {new Date(event.start_at).toLocaleDateString("ru-RU")} —{" "}
                    {new Date(event.end_at).toLocaleDateString("ru-RU")}
                  </p>
                </div>
              </Card>
            </Link>
          );
        })}
        {data.items.length === 0 ? (
          <Card className="p-6 text-sm text-text-secondary">
            События пока не опубликованы.
          </Card>
        ) : null}
      </section>
    </div>
  );
}
