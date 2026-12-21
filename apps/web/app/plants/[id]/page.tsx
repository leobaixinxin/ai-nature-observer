import { notFound } from "next/navigation";
import { z } from "zod";

import { PlantDetail } from "../../../components/plants/plant-detail";
import { getPlant, getRecentObservations } from "../../../lib/api-client";

export const dynamic = "force-dynamic";

export default async function PlantDetailPage({ params }: { params: { id: string } }) {
  if (!z.string().uuid().safeParse(params.id).success) notFound();

  const plant = await getPlant(params.id);
  if (plant === null) notFound();

  try {
    const observations = await getRecentObservations(params.id);
    return <PlantDetail plant={plant} observations={observations} />;
  } catch (error) {
    console.error("Unable to load plant observations", error);
    return <PlantDetail plant={plant} observations={[]} historyUnavailable />;
  }
}
