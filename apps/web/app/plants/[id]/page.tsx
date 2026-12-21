import { notFound } from "next/navigation";
import { z } from "zod";

import { PlantDetail } from "../../../components/plants/plant-detail";
import { getPlant, getRecentObservations } from "../../../lib/api-client";
import { requireServerUser } from "../../../lib/server-auth";

export const dynamic = "force-dynamic";

export default async function PlantDetailPage({ params }: { params: { id: string } }) {
  if (!z.string().uuid().safeParse(params.id).success) notFound();

  const { cookieHeader, user } = await requireServerUser();
  const plant = await getPlant(params.id, undefined, cookieHeader);
  if (plant === null) notFound();

  try {
    const observations = await getRecentObservations(params.id, 5, cookieHeader);
    return <PlantDetail plant={plant} observations={observations} username={user.username} />;
  } catch (error) {
    console.error("Unable to load plant observations", error);
    return <PlantDetail plant={plant} observations={[]} username={user.username} historyUnavailable />;
  }
}
