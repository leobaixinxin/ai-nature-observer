import { notFound } from "next/navigation";
import { z } from "zod";

import { ObservationDetail } from "../../../components/observations/observation-detail";
import { getAnalyses, getMedia, getObservation, getPlant } from "../../../lib/api-client";
import { requireServerUser } from "../../../lib/server-auth";

export const dynamic = "force-dynamic";

export default async function ObservationDetailPage({ params }: { params: { id: string } }) {
  if (!z.string().uuid().safeParse(params.id).success) notFound();

  const { cookieHeader, user } = await requireServerUser();
  const observation = await getObservation(params.id, cookieHeader);
  if (observation === null) notFound();

  const [plant, media, analyses] = await Promise.all([
    getPlant(observation.plant_id, undefined, cookieHeader),
    getMedia(params.id, cookieHeader),
    getAnalyses(params.id, cookieHeader),
  ]);
  if (plant === null) notFound();

  return <ObservationDetail observation={observation} plant={plant} initialMedia={media} initialAnalyses={analyses} username={user.username} />;
}
