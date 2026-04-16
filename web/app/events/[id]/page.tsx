import EventParticipantsClient from "@/components/EventParticipantsClient";
import RealtimeBadge from "@/components/RealtimeBadge";
import Card from "@/components/ui/Card";
import { apiBaseUrl } from "@/lib/api";
import type { EventDetail, Paginated, Participant } from "@/lib/types";

type EventDetailsPageProps = {
  params: Promise<{
    id: string;
  }>;
};

async function getEvent(eventId: string): Promise<EventDetail | null> {
  const response = await fetch(`${apiBaseUrl()}/events/${eventId}`, { cache: "no-store" });
  if (!response.ok) {
    return null;
  }
  return response.json();
}

async function getParticipants(eventId: string): Promise<Paginated<Participant>> {
  const response = await fetch(`${apiBaseUrl()}/participants?event_id=${eventId}&page=1&page_size=50`, {
    cache: "no-store",
  });
  if (!response.ok) {
    return { items: [], page: 1, page_size: 50, total: 0 };
  }
  return response.json();
}

export default async function EventDetailsPage({ params }: EventDetailsPageProps) {
  const { id } = await params;
  const [event, participants] = await Promise.all([getEvent(id), getParticipants(id)]);

  if (!event) {
    return <Card className="p-6 text-sm text-text-secondary">Мероприятие не найдено.</Card>;
  }

  return (
    <div className="space-y-8">
      <section className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_260px]">
        <div className="space-y-4">
          <RealtimeBadge label="Лидерборд онлайн" />
          <h1 className="page-title">{event.title}</h1>
          <p className="page-copy max-w-2xl">{event.description}</p>
        </div>
        <Card className="p-5">
          <p className="eyebrow">Правила</p>
          <p className="mt-2 text-sm text-text-secondary">
            Бесплатно: {event.voting_rules?.free_votes_per_period ?? 1} раз в{" "}
            {event.voting_rules?.free_vote_period_hours ?? 24} ч
          </p>
          <p className="text-sm text-text-secondary">
            Платный голос: {event.voting_rules?.paid_vote_price ?? 10} ₽
          </p>
        </Card>
      </section>

      <section>
        <EventParticipantsClient eventId={id} initialParticipants={participants.items} />
      </section>
    </div>
  );
}
