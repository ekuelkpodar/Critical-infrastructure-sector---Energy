import type { Metadata } from "next";
import { Callout } from "@atlas/ui";
import { Library } from "@/components/Library";
import { BowTie, HierarchyOfControls, ProtectionLayers, SwissCheese } from "@/components/SafetyDiagrams";

export const metadata: Metadata = { title: "Reliability and Operational Safety", description: "How the energy sector keeps the lights on and people safe: grid protection and restoration, cold-weather and wildfire preparedness, pipeline integrity, control room management, worker electrical safety and nuclear safety culture." };
export default function Page() {
  return <Library href="/reliability" table="safety_controls" title="Reliability and Operational Safety" noun="topics"
    description="Reliability means delivering energy without interruption; operational safety means doing it without harming workers, the public or the environment. Start with four ideas, then explore each topic."
    notice={<Callout title="Prevention-focused">This module explains how outages and accidents are prevented and how service is restored. It contains no information on how to cause equipment failures, outages or releases.</Callout>}
    before={() => <section aria-label="Core concepts" className="grid gap-5 lg:grid-cols-2"><ProtectionLayers /><SwissCheese /><BowTie /><HierarchyOfControls /></section>} />;
}
